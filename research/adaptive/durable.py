"""Do the storage layouts keep their word when things go wrong, and when several writers share one store?
crash    a process applies corrections and reports each one after it commits. It is killed without warning 40 times, on one store.
         After each kill: nothing reported may be missing, nothing half-written may show, and answers must match a full replay.
         This kills the process and not the machine, so it says nothing about power loss.
writers  1, 2 and 4 processes correct sources at once, each on its own fork. Every answer is then checked against a replay in commit order."""
import sys,os,json,time,random,signal,struct,sqlite3,subprocess,tempfile
from history import LAYOUTS,graph,plan,correct,ask,truth,CASE,EV
KINDS=('log','status','bynode','lmdb','pages'); N,HUB=2000,100
def newest(d,kind):
    if kind=='lmdb': return max((struct.unpack('>III',k)[2] for k,_ in d.t.cursor(db=d.S)),default=0)
    return d.db.execute('SELECT max(rev) FROM '+('top' if kind=='pages' else 'state')).fetchone()[0] or 0
def questions(g,total,pins,k=40): return [(1+g.randrange((total-1)//CASE)*CASE+EV+g.randrange(CASE-EV),*g.choice(pins)) for _ in range(k)]
def crash(kind,kills=40):
    total,routes=graph(N,HUB); script=plan(total,30000,0); script=[x if i%25 else ('set',0,0,x[3],None) for i,x in enumerate(script)]; state={}; fixed=[]
    for _,s,p,r,_ in script: d=1-state.get(s,0); state[s]=d; fixed.append(('set',s,p,r,d)) # one wide correction in 25, so many kills land inside a large write
    g=random.Random(2); lost=torn=inside=busy=0
    with tempfile.TemporaryDirectory(dir='.') as t:
        f=os.path.join(t,'x'); D=LAYOUTS[kind](f,routes); D.close(); json.dump(fixed,open(os.path.join(t,'script'),'w')); have=0
        for k in range(kills):
            p=subprocess.Popen([sys.executable,__file__,'apply',kind,f,os.path.join(t,'script'),str(have)],stdout=subprocess.PIPE); p.stdout.readline(); time.sleep(g.uniform(.005,.12)); p.send_signal(signal.SIGKILL)
            said=[int(x) for x in p.communicate()[0].split(b'\n')[:-1] if x]; acked=max(said,default=have)
            D=LAYOUTS[kind](f); real=newest(D,kind); lost+=real<acked; inside+=real>acked; busy+=real<len(fixed); have=real; qs=questions(g,total,[(0,r) for r in range(max(1,real-3),real+1)])+[(c,0,max(1,real)) for c,xs in routes if 0 in xs][:20]
            torn+=[ask(D,*q) for q in qs]!=truth(total,routes,fixed[:real],qs); D.close()
    return dict(test='crash',kind=kind,kills=kills,killed_while_working=busy,corrections=have,lost=lost,wrong_after_reopen=torn,committed_but_not_yet_reported=inside)
def take(d):
    if hasattr(d,'env'): v=struct.unpack('>I',d.t.get(b'next',db=d.R))[0]; d.t.put(b'next',struct.pack('>I',v+1),db=d.R); return v
    v=d.db.execute('SELECT v FROM counter').fetchone()[0]; d.db.execute('UPDATE counter SET v=v+1'); return v
def writers(kind,k,each=300):
    total,routes=graph(20000,HUB); script=plan(total,50,0); g=random.Random(6)
    with tempfile.TemporaryDirectory(dir='.') as t:
        f=os.path.join(t,'x'); D=LAYOUTS[kind](f,routes); [correct(D,*x[1:]) for x in script]; at=len(script); forks=[('fork',p,0,at) for p in range(1,k+1)]; [D.fork(*x[1:]) for x in forks]
        if kind=='lmdb': D.begin(); D.t.put(b'next',struct.pack('>I',at+1),db=D.R); D.commit()
        else: D.db.execute('CREATE TABLE counter(v INT)'); D.db.execute('INSERT INTO counter VALUES(?)',(at+1,))
        D.close(); ps=[subprocess.Popen([sys.executable,__file__,'write',kind,f,str(p),str(each)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) for p in range(1,k+1)]; [p.stdout.readline() for p in ps]; t0=time.perf_counter(); [(p.stdin.write('go\n'),p.stdin.flush()) for p in ps]
        outs=[json.loads(p.stdout.readline()) for p in ps]; wall=time.perf_counter()-t0; [p.communicate() for p in ps]; done=sorted((x for o in outs for x in o['done']),key=lambda x:x[2]); revs=[x[2] for x in done]; assert revs==list(range(at+1,at+1+k*each)),'a revision was lost or reused'
        full=script+forks+[('set',*x) for x in done]; D=LAYOUTS[kind](f); pins=[(x[1],x[2]) for x in done]; qs=questions(g,total,pins,60); ok=[ask(D,*q) for q in qs]==truth(total,routes,full,qs); D.close(); w=sorted(x for o in outs for x in o['ms'])
    return dict(test='writers',kind=kind,writers=k,corrections=k*each,per_second=round(k*each/wall),median_ms=round(w[len(w)//2],2),p99_ms=round(w[int(.99*len(w))],2),answers_match=ok)
if __name__=='__main__':
    a=sys.argv[1:]
    if a and a[0]=='apply':
        D=LAYOUTS[a[1]](a[2]); s=json.load(open(a[3]))[int(a[4]):]; print(flush=True)
        for x in s: correct(D,*x[1:]); print(x[3],flush=True)
        time.sleep(9)
    elif a and a[0]=='write':
        D=LAYOUTS[a[1]](a[2]); p,n=int(a[3]),int(a[4]); g=random.Random(p); st={}; done=[]; ms=[]; print(flush=True); sys.stdin.readline()
        for _ in range(n):
            s=1+g.randrange(200)*CASE+g.randrange(EV) if g.random()<.98 else 0; d=1-st.get(s,0); st[s]=d; got=[]; t=time.perf_counter(); correct(D,s,p,lambda D:got.append(take(D)) or got[0],d); ms.append((time.perf_counter()-t)*1e3); done.append((s,p,got[0],d))
        print(json.dumps(dict(done=done,ms=ms)),flush=True)
    else:
        for k in KINDS: print(json.dumps(crash(k,int(a[0]) if a else 40)),flush=True)
        for k in KINDS:
            for w in(1,2,4): print(json.dumps(writers(k,w,int(a[1]) if a else 300)),flush=True)
