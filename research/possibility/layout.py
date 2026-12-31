"""Same records, same engine, different physical ordering of unknowns.
random: unknowns arrive in arbitrary order. learned: ordering computed only from which unknowns appear together in records."""
import random,sys,json,time,subprocess,resource,logging; logging.disable(30); sys.setrecursionlimit(10**6)
from families import F; from case import V,names
def learned(c):
    nb={u:set() for u in c['unknowns']}
    for r in c['log']:
        us=names(r['says']) if r['kind']=='evidence' else ()
        for u in us: nb[u]|=us-{u}
    left=set(nb); when={}; up={} # min-degree elimination, then depth-first walk of the elimination tree
    while left:
        u=min(left,key=lambda x:(len(nb[x]),x)); left.discard(u); when[u]=len(when); up[u]=set(nb[u])
        for a in nb[u]: nb[a]|=nb[u]-{a}; nb[a].discard(u)
    kids={}; roots=[]
    for u in when:
        if up[u]: kids.setdefault(min(up[u],key=when.get),[]).append(u)
        else: roots.append(u)
    out=[]; st=roots
    while st: u=st.pop(); out.append(u); st+=kids.get(u,[])
    return out
if __name__=='__main__':
    if len(sys.argv)>1:
        resource.setrlimit(resource.RLIMIT_AS,(4<<30,)*2)
        fam,n,how,seed=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]); from engine import Engine
        c=F[fam](n,seed); o=list(c['unknowns'])
        if how!='authored': random.Random(seed+7).shuffle(o); c['unknowns']=o
        t=time.perf_counter()
        if how=='learned': o=learned(c)
        plan=time.perf_counter()-t; e=Engine(c,'view',reorder=how=='sifting',order=o); t=time.perf_counter(); r=e.verdict(V(),'C'); ms=(time.perf_counter()-t)*1e3
        print(json.dumps(dict(ms=round(ms,1),plan_ms=round(plan*1e3,1),nodes=len(e.sets(V())[0]),worlds=str(r['worlds'])))); sys.exit()
    for fam,ns in dict(shared=[40,60,80,100,400,2000],otel=[60,120,240,480],weak=[40,60,80],adversarial=[40,60]).items():
        for n in ns:
            for how in('random','sifting','learned','authored'):
                res=[]
                for seed in range(3):
                    try: p=subprocess.run([sys.executable,__file__,fam,str(n),how,str(seed)],capture_output=True,text=True,timeout=30); res.append(json.loads(p.stdout) if p.returncode==0 else 'memory')
                    except subprocess.TimeoutExpired: res.append('timeout')
                print(json.dumps(dict(family=fam,n=n,order=how,runs=res)),flush=True)
                
