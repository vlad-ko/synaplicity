"""Update the reasoning structure in place when a record is withdrawn or restored, or rebuild it?
Each method answers every conclusion after each of a run of single corrections, using the same learned order.
rebuild   start an empty engine and compile the records in force
warm      compile everything again in the same engine, so its cache can reuse earlier work
switches  one structure where every record has an on/off switch (Darwiche 2000). A correction sets a switch
tree      a balanced tree over the records. Each branch joins the two below it. A correction redoes one path to the top
summary   the same tree, but each branch forgets the unknowns that nothing above it mentions. Keeps verdicts, gives up counts
solver    no structure of its own. An incremental SAT solver is asked again after each correction
tree and summary keep the top of every past version, so an old version is read without redoing anything."""
import sys,os,json,time,random,hashlib,resource,subprocess,statistics as st,logging; logging.disable(30); sys.setrecursionlimit(10**6)
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','possibility'))
from case import V,names; from engine import Engine; import ordering
T=time.perf_counter
def workload(spec):
    p=spec.split('-')
    if p[0]=='linked':
        from portfolio import portfolio
        return portfolio(*map(int,p[1:]))
    from families import F
    return F[p[0]](int(p[1]))
class Tree:
    """Branches are stored bottom up. Node i joins 2i and 2i+1."""
    def __init__(s,e,c,order,forget):
        s.e=e; s.b=b=e.b; pos={u:i for i,u in enumerate(order)}
        ev=sorted((r for r in c['log'] if r['kind']=='evidence'),key=lambda r:(max((pos[u] for u in names(r['says'])),default=0),r['id']))
        s.n=1
        while s.n<len(ev): s.n*=2
        s.leaf={r['id']:s.n+i for i,r in enumerate(ev)}; s.full={r['id']:e.f(r['says']) for r in ev}
        W,s.S=e.build([r for r in c['log'] if r['kind']=='rule'],lambda r:b.true)
        s.drop={}
        if forget:
            keep=set().union(*[b.support(x) for x in s.S.values()]); top={}
            for r in ev:
                for u in names(r['says']):
                    i=s.leaf[r['id']]; j=top.get(u,i)
                    while i!=j: i,j=(i//2,j) if i>j else (i,j//2)
                    top[u]=i
            for u,i in top.items():
                if 'u.'+u not in keep: s.drop.setdefault(i,[]).append('u.'+u)
        s.t=[b.true]*(2*s.n)
        for i,f in s.full.items(): s.t[s.leaf[i]]=s.trim(s.leaf[i],f)
        for i in range(s.n-1,0,-1): s.join(i)
    def trim(s,i,f): d=s.drop.get(i); return s.b.exist(d,f) if d else f
    def join(s,i): s.t[i]=s.trim(i,s.t[2*i]&s.t[2*i+1])
    def set(s,rec,on):
        i=s.leaf[rec]; s.t[i]=s.trim(i,s.full[rec]) if on else s.b.true; i//=2
        while i: s.join(i); i//=2
    def words(s,W=None): W=s.t[1] if W is None else W; return tuple(s.e.word(W,s.S[c]) for c in sorted(s.S))
def corrections(c,n,seed=5):
    g=random.Random(seed); ev=sorted(r['id'] for r in c['log'] if r['kind']=='evidence'); aside=set(); out=[]
    for _ in range(n):
        x=g.choice(sorted(aside)) if aside and g.random()<.4 else g.choice(ev); on=x in aside; aside^={x}; out.append((x,on,sorted(aside)))
    return out
def one(spec,how,n):
    c=workload(spec); order=ordering.improved(c); jobs=corrections(c,n); C=sorted(c['conclusions']); t=T(); past=[]; extra={}
    new=lambda mode='view':Engine(c,mode,reorder=False,order=order)
    view=lambda e,a:(lambda q:tuple(e.word(q[0],q[1][x]) for x in C))(e.sets(V(aside=a)))
    if how=='solver':
        from satengine import Sat; s=Sat(c); first=tuple(s.verdict(V(),x)['verdict'] if isinstance(s.verdict(V(),x),dict) else s.verdict(V(),x) for x in C)
        def step(x,on,a): return tuple((lambda r:r['verdict'] if isinstance(r,dict) else r)(s.verdict(V(aside=a),q)) for q in C)
    elif how=='rebuild': first=view(new(),[]); step=lambda x,on,a:view(new(),a)
    elif how in('warm','switches'):
        e=new('once' if how=='switches' else 'view'); first=view(e,[])
        def step(x,on,a): e.cache.clear(); return view(e,a)
    else:
        e=new(); s=Tree(e,c,order,how=='summary'); first=s.words(); before=len(e.b)
        def step(x,on,a): s.set(x,on); past.append(s.t[1]); return s.words()
    setup=T()-t; took=[]; ans=[first]; print(json.dumps(dict(setup_s=round(setup,2))),file=sys.stderr,flush=True)
    for j in jobs: t=T(); ans.append(step(*j)); took.append((T()-t)*1e3)
    if past:
        g=random.Random(4); idx=[g.randrange(n) for _ in range(200)]; t=T(); ok=all(s.words(past[i])==ans[i+1] for i in idx); extra=dict(past_read_ms=round((T()-t)/200*1e3,3),nodes_first=before,nodes_all_versions=len(e.b),top_nodes=len(s.t[1])); assert ok
        if how=='tree': # exact counts must match a fresh compile
            for i in range(0,n,max(1,n//4)): r=new(); W,_=r.sets(V(aside=jobs[i][2])); assert r.n(W)==e.n(past[i])
    q=sorted(took); return dict(workload=spec,how=how,unknowns=len(order),records=len(c['log']),corrections=n,setup_s=round(setup,2),median_ms=round(st.median(q),2),p99_ms=round(q[int(.99*len(q))],2),max_ms=round(q[-1],1),peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024),different_answers=len(set(ans)),answers=hashlib.md5(repr(ans).encode()).hexdigest()[:10],prefix=hashlib.md5(repr(ans[:21]).encode()).hexdigest()[:10],**extra)
if __name__=='__main__':
    if len(sys.argv)>1: print(json.dumps(one(sys.argv[1],sys.argv[2],int(sys.argv[3])))); sys.exit()
    for spec in('linked-4-6-0','linked-8-3-0','linked-8-3-1','linked-8-3-2','linked-16-3-0','linked-32-3-0','shared-4000','otel-600','weak-40','weak-60','weak-80','adversarial-60'):
        for how in('rebuild','warm','switches','tree','summary','solver'):
            n=20 if how=='rebuild' else 300 # rebuilding is steady, so a shorter run is enough. Its answers are compared over the shared first 20
            try: p=subprocess.run([sys.executable,__file__,spec,how,str(n)],capture_output=True,text=True,timeout=120); r=p.stdout.strip() if p.returncode==0 else json.dumps(dict(workload=spec,how=how,end=(p.stderr[-160:] or 'killed %d'%p.returncode)))
            except subprocess.TimeoutExpired as x: r=json.dumps(dict(workload=spec,how=how,end='over 120 s',setup_done=bool(x.stderr and b'setup_s' in x.stderr)))
            print(r,flush=True)
