"""Many investigations in one store. Copies of the three real cases, joined by invented cross-links. The links are synthetic."""
import random
from case import load,V
from postmortems import ALL,build
from engine import Resolver
from pysat.solvers import Solver
def ren(f,p): return p+f if isinstance(f,str) else f if isinstance(f,bool) else [f[0]]+[ren(x,p) for x in f[1:]]
def portfolio(k,links,seed=0):
    U=[]; log=[]; view={'aws':V(known=9000),'cloudflare':V(known=205),'hawaii':V('public',known=30000)} # late but still open moments
    for i in range(k):
        for n in ALL:
            c=build(n); p=f'{n}{i}.'
            keep=[u for u in c['unknowns'] if c['introduced'][u]<=view[n]['known']]; U+=[p+u for u in keep]
            for r in Resolver(c).force(view[n]):
                if r['kind']=='evidence': log.append(dict(id=f'{n[0]}{i}-{r["id"]}',kind='evidence',known=0,says=ren(r['says'],p)))
                elif r['kind']=='rule' and i==0: log.append(dict(id=f'{n[0]}{i}-{r["id"]}',kind='rule',known=0,when=[('!' if x[0]=='!' else '')+p+x.lstrip('!') for x in r['when']],**{'for':r['for']}))
    if links and k>1:
        from satengine import Sat
        base=load(dict(unknowns=U,log=[dict(r) for r in log])); S=Sat(base); g=random.Random(seed); S.sol.set_phases([v if g.random()<.5 else -v for v in S.u.values()]); assert S.sol.solve(S.assume(V())); m=set(S.sol.get_model()); h={u:S.u[u] in m for u in U}
        by={}
        for u in U: by.setdefault(u.split('.')[0],[]).append(u)
        groups=list(by)
        for j in range(3,len(groups)):
            for q in range(links): # each investigation shares facts with random earlier ones
                a=g.choice(by[groups[j]]); b=g.choice(by[groups[g.randrange(j)]]); la,lb=(u if g.random()<.5 else ['not',u] for u in(a,b)); t=lambda l:h[l] if isinstance(l,str) else not h[l[1]]
                if not(t(la) or t(lb)): la=a if h[a] else ['not',a]
                log.append(dict(id=f'link-{j}-{q}',kind='evidence',known=0,says=['or',la,lb]))
    return load(dict(unknowns=U,log=log))
