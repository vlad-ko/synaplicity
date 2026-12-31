"""Does learned organization pay for itself across restarts, and when the workload changes?
Twelve sessions, each a new process that opens a SQLite file, makes three changes, answers after each, saves and exits.
At session 7 two new investigations and a third of the links arrive for the first time.
fixed     a good hand-made order that already knows where the late arrivals belong
arrival   starts every session from the order records arrived in and lets the engine reorganize as it goes
forget    computes an order from the records again in every session, remembers nothing
learn     computes that order once, keeps it in SQLite, places newcomers beside records they share, never revises it
remember  the same, but also reorganizes when the structure has doubled, and keeps the result
trial     the same as remember, but times a rebuild with the new order and keeps it only if that was faster. The trial is charged to it"""
import sys,os,json,time,sqlite3,random,subprocess,tempfile,hashlib,logging; logging.disable(30); sys.setrecursionlimit(10**6)
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','possibility'))
from case import load,V,names
SESSIONS=12; LATE=7
def make(path,k,links,seed):
    from portfolio import portfolio
    c=portfolio(k,links,seed); last={f'{n}{i}' for n in('aws','cloudflare','hawaii') for i in(k-1,)}|{f'aws{k-2}'}
    held=lambda r:r['kind']=='evidence' and (any(u.split('.')[0] in last for u in names(r['says'])) or (r['id'].startswith('link-') and int(r['id'].split('-')[2])%3==2))
    g=random.Random(seed); rows=[r for r in c['log'] if not held(r)]; late=[r for r in c['log'] if held(r)]; g.shuffle(rows); g.shuffle(late)
    db=sqlite3.connect(path); db.executescript('PRAGMA journal_mode=WAL;PRAGMA synchronous=FULL;CREATE TABLE log(seq INTEGER PRIMARY KEY,session INT,body TEXT);CREATE TABLE aside(id TEXT PRIMARY KEY);CREATE TABLE organization(one INT PRIMARY KEY,body TEXT);CREATE TABLE hand(body TEXT);')
    strip=lambda r:json.dumps({a:b for a,b in r.items() if a!='revision'})
    with db: db.executemany('INSERT INTO log(session,body) VALUES(?,?)',[(1,strip(r)) for r in rows]+[(LATE,strip(r)) for r in late]); db.execute('INSERT INTO hand VALUES(?)',(json.dumps(c['unknowns']),))
    db.close()
def place(order,c):
    """Put each newcomer straight after the last known unknown it shares a record with."""
    order=list(order); known=set(order); new=[u for u in c['unknowns'] if u not in known]
    if not new: return order
    scopes=[names(r['says']) for r in c['log'] if r['kind']=='evidence']; by={}
    for s in scopes:
        for u in s: by.setdefault(u,[]).append(s)
    todo=new
    while todo:
        rest=[]
        for u in todo:
            near=[x for s in by.get(u,[]) for x in s if x in known]
            if near: i=max(order.index(x) for x in near); order.insert(i+1,u); known.add(u)
            else: rest.append(u)
        if len(rest)==len(todo): order.append(rest[0]); known.add(rest[0]); rest=rest[1:]
        todo=rest
    return order
def session(path,n,how):
    from engine import Engine; import dd.cudd as cudd; import ordering
    T=time.perf_counter; t0=T(); db=sqlite3.connect(path); db.execute('PRAGMA synchronous=FULL'); log=[json.loads(b) for (b,) in db.execute('SELECT body FROM log WHERE session<=? ORDER BY seq',(n,))]
    seen=dict.fromkeys(u for r in log for u in (sorted(names(r['says'])) if r['kind']=='evidence' else [x.lstrip('!') for x in r['when']])); c=load(dict(unknowns=list(seen),log=log)); aside={x for (x,) in db.execute('SELECT id FROM aside')}
    row=db.execute('SELECT body FROM organization').fetchone(); org=json.loads(row[0]) if row else None; read=T()-t0; t=T()
    if how=='fixed': hand=json.loads(db.execute('SELECT body FROM hand').fetchone()[0]); order=[u for u in hand if u in seen]
    elif org: order=place(org['order'],c)
    elif how!='arrival': order=ordering.improved(c)
    else: order=list(seen)
    adapt=T()-t; base=org and org.get('base'); revised=0; answer=0; g=random.Random(n*1009); ev=sorted(r['id'] for r in log if r['kind']=='evidence'); ans=[]; nodes=[]; q=c['conclusions'][0]
    for i in range(3):
        aside^={g.choice(ev)}; v=V(aside=sorted(aside)); t=T(); dyn=how=='arrival'
        e=Engine(c,'view',reorder=dyn,order=order); r=e.verdict(v,q); W=e.sets(v)[0]; answer+=T()-t; ans.append(str(sorted(r.items()))); nodes.append(len(W))
        if how in('remember','trial') and (base is None or len(W)>2*base):
            took=T()-t; old=order
            t=T(); cudd.reorder(e.b); order=sorted(c['unknowns'],key=lambda u:e.b.level_of_var('u.'+u)); base=max(50,len(e.sets(v)[0])); revised+=1
            if how=='trial':
                t2=T(); f=Engine(c,'view',reorder=False,order=order); f.verdict(v,q)
                if T()-t2>=took: order,base,revised=old,len(W),revised-1
            adapt+=T()-t
    t=T()
    with db:
        db.execute('DELETE FROM aside'); db.executemany('INSERT INTO aside VALUES(?)',[(x,) for x in aside])
        if how in('remember','learn','trial'): db.execute('INSERT OR REPLACE INTO organization VALUES(1,?)',(json.dumps(dict(order=order,base=base)),))
    db.close(); save=T()-t
    if n in(1,LATE,SESSIONS): # an unrelated solver must give the same verdict
        from satengine import Sat; assert Sat(c).verdict(V(aside=sorted(aside)),q)==r['verdict']
    print(json.dumps(dict(session=n,read_ms=round(read*1e3,1),adapt_ms=round(adapt*1e3,1),answer_ms=round(answer*1e3,1),save_ms=round(save*1e3,1),nodes=nodes,revised=revised,unknowns=len(seen),answers=hashlib.md5(''.join(ans).encode()).hexdigest()[:10])))
if __name__=='__main__':
    if len(sys.argv)>1: session(sys.argv[1],int(sys.argv[2]),sys.argv[3]); sys.exit()
    ONLY=os.environ.get('ONLY','').split(',') if os.environ.get('ONLY') else None; REPEAT=int(os.environ.get('REPEAT','1'))
    for k,links,seed in REPEAT*((8,3,0),(8,3,1),(8,3,2),(4,6,0),(4,6,1)):
        for how in('fixed','forget','learn','remember','trial')+(('arrival',) if seed==0 else ()):
            if ONLY and how not in ONLY: continue
            with tempfile.TemporaryDirectory() as d:
                f=os.path.join(d,'s.sqlite'); make(f,k,links,seed)
                for n in range(1,SESSIONS+1):
                    try: p=subprocess.run([sys.executable,__file__,f,str(n),how],capture_output=True,text=True,timeout=60); r=json.loads(p.stdout) if p.returncode==0 else dict(session=n,end=p.stderr[-150:])
                    except subprocess.TimeoutExpired: r=dict(session=n,end='timeout')
                    print(json.dumps(dict(workload=f'{k}-{links}-{seed}',how=how,**r)),flush=True)
                    if 'end' in r: break
