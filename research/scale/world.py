"""An invented company. Services depend on a few others and on shared platforms. Some have a spare. A hidden truth says what is broken."""
import random
def company(n,seed=0,platforms=5,local=50):
    r=random.Random(seed); R={}; U={}
    for i in range(n):
        U[f'broken{i}']='bool'
        if i<platforms: R[f'down{i}']=f'broken{i}'; continue
        pool=range(max(0,i-local),i); d=r.sample(pool,min(len(pool),r.choice([1,1,2,3]))); need=[f'down{x}' for x in d]
        if len(need)>1 and r.random()<.4: need=[['and',*need]] # either one is enough
        if r.random()<.3: need.append(f'down{r.randrange(platforms)}')
        R[f'down{i}']=['or',f'broken{i}',*need]
    return dict(steps=0,unknowns=U,rules=R,evidence={})
def plain(m,truth):
    """What really happens. Shares no code with the engine."""
    v=dict(truth)
    def ev(e):
        if isinstance(e,str): return v[e]
        if isinstance(e,(bool,int)): return e
        a=[ev(x) for x in e[1:]]; return {'or':any,'and':all,'not':lambda x:not x[0]}[e[0]](a)
    for k,e in m['rules'].items(): v[k]=ev(e)
    return v
def incident(m,seed,seen,causes=2):
    """Something breaks, and some services are looked at, mostly near the trouble."""
    r=random.Random(seed); n=len(m['unknowns']); T={f'broken{i}':False for i in range(n)}
    for i in r.sample(range(n//2),causes): T[f'broken{i}']=True
    v=plain(m,T); down=[i for i in range(n) if v[f'down{i}']]; look=set(r.sample(down,min(len(down),seen//2)))|set(r.sample(range(n),min(n,seen-seen//2))); m['evidence']={f'saw{i}':dict(says=f'down{i}@0' if v[f'down{i}'] else ['not',f'down{i}@0']) for i in sorted(look)}; root=r.choice([i for i in range(n) if T[f'broken{i}']]); return T,v,root
