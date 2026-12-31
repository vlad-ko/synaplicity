"""Score every method on the held-out streams, end to end. BUDGET: 30 seconds and 1 GB per stream, setup included. Three runs each, in fresh processes.
A run over budget is a failure and is charged the full 30 seconds. It is never counted as an answer.
python3 run.py results/held.jsonl      all held-out streams
python3 run.py results/fresh.jsonl fresh   second round, new seeds, for the tail fix
python3 run.py results/train.jsonl train   the training cases, for comparison"""
import sys,os,json,time,hashlib,subprocess,tempfile,random,sqlite3,statistics as st
import streams,methods as M
SECONDS,MB,REPEAT=30,1024,3; T=time.perf_counter
def rss(k='VmHWM'): return int(next(l for l in open('/proc/self/status') if l.startswith(k)).split()[1])//1024
def child(f,how):
    s=json.load(open(f)); before=rss(); t0=T(); m=M.METHODS[how](s['unknowns'],s['start']); setup=T()-t0; lat=[]; ans=[]; ch=0.; spent=setup; end=None
    for i,e in enumerate(s['events']):
        t=T()
        if e[0] in('set','add'): m.change(e); d=T()-t; ch+=d
        else: ans.append(m.ask(e[-2],e[-1],e[1] if e[0]=='past' else None)); d=T()-t
        spent+=d; lat.append(d)
        if spent>SECONDS: end='over 30 s'; break
        if i%50==0 and rss('VmRSS')>MB: end='over 1 GB'; break
    if rss()>MB: end=end or 'over 1 GB'
    l=sorted(lat); r=dict(total_s=round(spent,4),setup_s=round(setup,4),change_s=round(ch,4),ask_s=round(spent-setup-ch,4),p50_us=round(l[len(l)//2]*1e6,1),p99_us=round(l[int(.99*len(l))]*1e6),max_ms=round(l[-1]*1e3,1),peak_mb=rss(),before_mb=before,answers=len(ans),hash=hashlib.md5(json.dumps(ans).encode()).hexdigest()[:12])
    if end: r['end']=end
    alt=m if isinstance(m,M.Solver) else m.alt; r['searches']=alt.calls if alt else 0
    if isinstance(m,M.Always): r.update(builds=m.builds,failed_builds=m.fail,read=m.read,deciding_s=round(m.switch,4),went_back=getattr(m,'back',None),width=getattr(m,'width',None))
    if len(sys.argv)>4: # keep the store, for the reopening test
        d=sqlite3.connect(sys.argv[4]); d.execute('CREATE TABLE rec(i INTEGER PRIMARY KEY,body TEXT)'); d.execute('CREATE TABLE change(v INTEGER PRIMARY KEY,i INT,state INT)')
        d.executemany('INSERT INTO rec VALUES(?,?)',enumerate(map(json.dumps,m.log.recs))); d.executemany('INSERT INTO change VALUES(?,?,?)',[(v,i,o) for v,(i,o) in enumerate(m.log.changes[1:],1)]); d.commit(); d.close()
    print(json.dumps(r)); sys.stdout.flush(); os._exit(0)
def stored(f):
    d=sqlite3.connect(f); recs=[json.loads(x) for x, in d.execute('SELECT body FROM rec ORDER BY i')]; ch=list(d.execute('SELECT i,state FROM change ORDER BY v')); d.close(); log=M.Log(recs); first={}; adds=set()
    log.epochs=[0]; log.changes=[None]
    for v,(i,o) in enumerate(ch,1): log.changes.append((i,bool(o))); log.on[i]=bool(o); log.epochs.append(v if i in log.watch else log.epochs[-1])
    return log
def reopen(f,store,how):
    """A new process opens the store and answers 200 questions about old versions. Thirty are checked by a solver built from nothing for that version alone."""
    s=json.load(open(f)); t=T(); log=stored(store); m=M.METHODS[how](s['unknowns'],None,log=log); opened=T()-t; g=random.Random(9); qs=[]; v=0
    for e in s['events']:
        if e[0] in('set','add'): v+=1
        else: qs.append((e[1] if e[0]=='past' else v,e[-2],e[-1]))
    qs=g.sample(qs,min(200,len(qs))); lat=[]; ans=[]
    for v,c,k in qs: t=T(); ans.append(m.ask(c,k,v)); lat.append(T()-t)
    bad=0
    if how=='careful':
        from check import static,sup; from satengine import Sat; from case import V
        for (v,c,k),a in list(zip(qs,ans))[:30]:
            x=static(s,log,v); q=Sat(x,'cadical153')
            if c in x['conclusions']: bad+=q.verdict(V(suppose=sup(k)),c)!=a
            else: bad+=a not in('unsupported','contradiction')
    print(json.dumps(dict(open_ms=round(opened*1e3,1),first_ms=round(lat[0]*1e3,2),old_us=round(st.median(lat)*1e6),stored_bytes=os.path.getsize(store),old_hash=hashlib.md5(json.dumps(ans).encode()).hexdigest()[:12],wrong_against_replay=bad if how=='careful' else None))); sys.stdout.flush(); os._exit(0)
def call(*a):
    try: p=subprocess.run([sys.executable,__file__,*a],capture_output=True,text=True,timeout=SECONDS*3)
    except subprocess.TimeoutExpired: return dict(end='killed after 90 s')
    return json.loads(p.stdout) if p.returncode==0 and p.stdout else dict(end=('crashed: '+p.stderr[-200:]).strip())
if __name__=='__main__':
    if sys.argv[1]=='child': child(sys.argv[2],sys.argv[3])
    if sys.argv[1]=='reopen': reopen(*sys.argv[2:5])
    which=sys.argv[2] if len(sys.argv)>2 else 'held'; specs=dict(held=streams.held,fresh=streams.fresh,train=lambda:[(k,z,0,m,3000) for k,z in streams.TRAIN for m in streams.MIX])[which](); HOWS=dict(held=('solver','careful','summary','selector'),fresh=('solver','careful','brisk')).get(which,tuple(M.METHODS))
    with open(sys.argv[1],'w') as out,tempfile.TemporaryDirectory() as d:
        for n,spec in enumerate(specs):
            f=os.path.join(d,'s'); s=streams.build(spec); json.dump(s,open(f,'w')); rows=[]; hows=list(HOWS)
            for rep in range(REPEAT):
                for how in hows[rep:]+hows[:rep]: # rotate the order, so no method always goes first
                    db=os.path.join(d,'db'+how); a=['child',f,how]+([db] if rep==0 else []); os.path.exists(db) and rep==0 and os.remove(db); rows.append(dict(stream=s['name'],mix=spec[3],events=len(s['events']),unknowns=len(s['unknowns']),records=len(s['start']),how=how,rep=rep,**call(*a)))
            for how in hows:
                if os.path.exists(os.path.join(d,'db'+how)) and not any('end' in r for r in rows if r['how']==how): rows.append(dict(stream=s['name'],mix=spec[3],how=how,reopened=True,**call('reopen',f,os.path.join(d,'db'+how),how)))
            for h in('hash','old_hash'):
                x={r[h] for r in rows if h in r and 'end' not in r}; assert len(x)<2,(spec,'methods disagree',h)
            assert not any(r.get('wrong_against_replay') for r in rows),(spec,'wrong answer')
            for r in rows: out.write(json.dumps(r)+'\n')
            out.flush(); print(n+1,'/',len(specs),s['name'],spec[3],{h:round(st.median([SECONDS if 'end' in r else r['total_s'] for r in rows if r['how']==h and 'rep' in r]),3) for h in hows},flush=True)
