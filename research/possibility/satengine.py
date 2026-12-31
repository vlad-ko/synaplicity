"""Second engine and strong baseline: one incremental SAT solver, every record behind an assumption switch.
Answers verdicts, breakers and support sets. It does not count."""
from pysat.solvers import Solver
from pysat.examples.hitman import Hitman
from engine import Resolver,plan
class Sat(Resolver):
    def __init__(s,case,solver='g4'):
        super().__init__(case); s.k=0; s.sol=solver if not isinstance(solver,str) else Solver(solver); s.T=s.new(); s.sol.add_clause([s.T]); s.u={x:s.new() for x in case['unknowns']}
        s.all=[r for r in case['log'] if r['kind'] in('evidence','rule')]; s.on={r['id']:s.new() for r in s.all}; 
        for r in s.all:
            if r['kind']=='evidence': s.sol.add_clause([-s.on[r['id']],s.f(r['says'])])
        rules=[r for r in s.all if r['kind']=='rule']; s.sup={c:-s.T for c in case['conclusions']}
        for group,cyclic in plan(rules):
            for _ in range(len(group) if cyclic else 1): # after as many rounds as members, a cycle has settled
                now=dict(s.sup)
                for c in group:
                    lit=lambda x: now[x[1:]] if x[0]=='=' else s.on[x[1:]] if x[0]=='@' else -s.u[x[1:]] if x[0]=='!' else s.u[x]
                    s.sup[c]=s.OR([s.AND([s.on[r['id']]]+[lit(x) for x in r['when']]) for r in rules if r['for']==c])
    def new(s): s.k+=1; return s.k
    def AND(s,l):
        v=s.new(); s.sol.add_clause([v]+[-x for x in l])
        for x in l: s.sol.add_clause([-v,x])
        return v
    def OR(s,l): return -s.AND([-x for x in l])
    def xor(s,a,b):
        v=s.new()
        for c in ([-v,a,b],[-v,-a,-b],[v,-a,b],[v,a,-b]): s.sol.add_clause(c)
        return v
    def f(s,x):
        if isinstance(x,bool): return s.T if x else -s.T
        if isinstance(x,str): return s.u[x]
        op,a=x[0],[s.f(y) for y in x[1:]]
        if op=='not': return -a[0]
        if op=='and': return s.AND(a)
        if op=='or': return s.OR(a)
        if op=='implies': return s.OR([-a[0],a[1]])
        if op=='iff': return -s.xor(*a)
        if op=='xor':
            r=a[0]
            for y in a[1:]: r=s.xor(r,y)
            return r
        none,one=s.T,-s.T
        for y in a: none,one=s.AND([none,-y]),s.OR([s.AND([one,-y]),s.AND([none,y])])
        return one
    def assume(s,v,drop=()):
        live={r['id'] for r in s.force(v)}-set(drop); return [s.on[i] if i in live else -s.on[i] for i in s.on]+[s.f(v['suppose'])]
    def verdict(s,v,c):
        a=s.assume(v); y=s.sol.solve(a+[s.sup[c]]); n=s.sol.solve(a+[-s.sup[c]])
        return 'possible' if y and n else 'necessary' if y else 'unsupported' if n else 'contradiction'
    def breakers(s,v,c,limit=None):
        """Implicit hitting set duality: alternate between candidate support sets and the breakers that refute them."""
        if s.verdict(v,c)!='necessary': return None
        rec=s.force(v); ev=[r['id'] for r in rec if r['kind']=='evidence']; base=[s.on[r['id']] for r in rec if r['kind']=='rule']; out=set(base)
        base+=[-x for i,x in s.on.items() if x not in out and i not in ev]+[s.f(v['suppose']),-s.sup[c]]
        nec=lambda keep: not s.sol.solve(base+[s.on[i] if i in keep else -s.on[i] for i in ev])
        br,su=set(),set() # breakers found so far are the sets to hit
        with Hitman(solver='g4') as h:
            while True:
                hs=h.get() if br else []
                if hs is None: break
                keep=set(hs)
                if nec(keep): su.add(frozenset(keep)); h.block(hs) if hs else None
                else:
                    for i in ev:
                        if i not in keep and not nec(keep|{i}): keep.add(i)
                    b=frozenset(ev)-keep; br.add(b); h.hit(list(b))
                if not hs and su: break
                if limit and len(su)+len(br)>=limit: return br,su
        return br,su
