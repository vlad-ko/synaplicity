"""Reference engine. Possibilities are held as one shared decision diagram (CUDD through the dd package).
mode='view': compile the records in force for each view.
mode='once': give every evidence record and rule a switch, compile a single structure, and answer any view by
setting switches. The second is the 'compile once, retract cheaply' idea from Darwiche (2000)."""
from itertools import combinations
import dd.cudd as cudd
from case import names
def plan(rules):
    """Group conclusions so each group is settled before anything that uses it. A group larger than one is a cycle."""
    dep={}
    for r in rules: dep.setdefault(r['for'],set()).update(x[1:] for x in r['when'] if x[0]=='=')
    idx={}; low={}; st=[]; on=set(); out=[]
    def go(v):
        idx[v]=low[v]=len(idx); st.append(v); on.add(v)
        for w in sorted(dep.get(v,())):
            if w not in idx: go(w); low[v]=min(low[v],low[w])
            elif w in on: low[v]=min(low[v],idx[w])
        if low[v]==idx[v]:
            g=[]
            while True:
                w=st.pop(); on.discard(w); g.append(w)
                if w==v: break
            out.append((g,len(g)>1 or v in dep.get(v,())))
    for v in sorted(dep):
        if v not in idx: go(v)
    return out
class Resolver:
    """Spec section 3: which records are in force."""
    def __init__(s,case): s.c=case
    def visible(s,v): return [r for r in s.c["log"] if s._visible(r,v) and (v["known"] is None or r["known"]<=v["known"])]
    def force(s,v):
        lim={}; b=v['branch']; top=v['revision'] if v['revision'] is not None else len(s.c['log'])
        while b is not None:
            lim[b]=top; parent=s.c['branches'][b]
            if parent is None: break
            b,top=parent[0],min(top,parent[1])
        aside=set(v['aside']); gone=set(); out=[]
        for r in reversed(s.c['log']):
            if r['revision']>lim.get(r['branch'],0) or r['id'] in aside or (v['known'] is not None and r['known']>v['known']): continue
            if r['id'] in gone: continue
            if r['kind']=='withdraw': gone.add(r['target'])
            out.append(r)
        return out[::-1]
class Engine(Resolver):
    def __init__(s,case,mode='view',reorder=True,order=None):
        super().__init__(case); s.mode=mode; s.b=cudd.BDD(memory_estimate=2*2**30); s.b.configure(reordering=reorder)
        s.un=[('u',u) for u in (order or case['unknowns'])]; s.cache={}; s.once=None
        s.all=[r for r in case['log'] if r['kind'] in('evidence','rule')]
        # Keep each switch next to the last unknown its record mentions. Placement decides the diagram's size.
        pos={u:i for i,(_,u) in enumerate(s.un)}; after={}
        for r in s.all:
            use=names(r['says']) if r['kind']=='evidence' else {x.lstrip('!') for x in r['when'] if x[0] not in '=@'}
            after.setdefault(max((pos[u] for u in use),default=len(pos)-1),[]).append('s.'+r['id'])
        s.b.declare(*[x for i,(_,u) in enumerate(s.un) for x in ['u.'+u]+(after.get(i,[]) if mode=='once' or len(s.all)<60 else [])])
    def f(s,x):
        b=s.b
        if isinstance(x,bool): return b.true if x else b.false
        if isinstance(x,str): return b.var('u.'+x)
        op,a=x[0],[s.f(y) for y in x[1:]]
        if op=='not': return ~a[0]
        if op=='implies': return ~a[0]|a[1]
        if op=='iff': return b.apply('equiv',a[0],a[1])
        if op=='one':
            none,one=b.true,b.false
            for y in a: none,one=none&~y,(one&~y)|(none&y)
            return one
        r=a[0] if a else (b.true if op=='and' else b.false)
        for y in a[1:]: r= r&y if op=='and' else r|y if op=='or' else b.apply('xor',r,y)
        return r
    def build(s,recs,sw):
        """sw(record) is that record's switch, or true when compiling a single view."""
        b=s.b; W=b.true; S={c:b.false for c in s.c['conclusions']}; on={r['id']:sw(r) for r in recs}
        for r in recs:
            if r['kind']=='evidence': W&= ~on[r['id']]|s.f(r['says'])
        rules=[r for r in recs if r['kind']=='rule']; fixed={}
        for r in rules:
            t=on[r['id']]
            for x in r['when']:
                if x[0]!='=': t&= on.get(x[1:],b.false) if x[0]=='@' else ~b.var('u.'+x[1:]) if x[0]=='!' else b.var('u.'+x)
            fixed[r['id']]=t
        for group,cyclic in plan(rules): # least fixed point, so a cycle never supports itself
            mine=[r for r in rules if r['for'] in group]
            while True:
                old={c:S[c] for c in group}
                for r in mine:
                    t=fixed[r['id']]
                    for x in r['when']:
                        if x[0]=='=': t&=S[x[1:]]
                    S[r['for']]|=t
                if not cyclic or all(S[c]==old[c] for c in group): break
        return W,S
    def switches(s,recs=None):
        if s.once is None:
            s.once=s.build(s.all,lambda r:s.b.var('s.'+r['id']))
        return s.once
    def sets(s,v):
        recs=[r for r in s.force(v) if r['kind'] in('evidence','rule')]; key=frozenset(r['id'] for r in recs)
        if key not in s.cache:
            if s.mode=='once':
                W,S=s.switches(); val={'s.'+r['id']:r['id'] in key for r in s.all}
                s.cache[key]=(s.b.let(val,W),{c:s.b.let(val,x) for c,x in S.items()})
            else: s.cache[key]=s.build(recs,lambda r:s.b.true)
        W,S=s.cache[key]
        return (W if v['suppose'] is True else W&s.f(v['suppose'])),S
    def n(s,x): 
        k=len(s.un); sup=len(s.b.support(x)); return 0 if x==s.b.false else round(s.b.count(x,nvars=sup))<<(k-sup) if sup<50 else s.exact(x)
    def exact(s,x): # CUDD counts in floating point; use integers above 2^50
        b=s.b; order=sorted((u for u in b.support(x)),key=b.level_of_var); pos={u:i for i,u in enumerate(order)}; memo={}
        def go(u,neg):
            if u==b.true or u==b.false: return (0 if (u==b.false)!=neg else 1),len(order)
            key=(int(u),neg)
            if key not in memo:
                i=pos[u.var]; g=neg^u.negated
                t=0
                for ch in (u.high,u.low):
                    c,l=go(ch,g); t+=c<<(l-i-1)
                memo[key]=(t,i)
            return memo[key]
        c,l=go(x,False); return c<<(l+len(s.un)-len(order))
    def word(s,W,S):
        f=s.b.false; return 'contradiction' if W==f else 'necessary' if W&~S==f else 'unsupported' if W&S==f else 'possible'
    def verdict(s,v,c):
        W,S=s.sets(v); return dict(verdict=s.word(W,S[c]),worlds=s.n(W),supporting=s.n(W&S[c]))
    def primes(s,g):
        b=s.b; memo={}
        def P(x):
            if x==b.false: return frozenset()
            if x==b.true: return frozenset([frozenset()])
            k=int(x)
            if k in memo: return memo[k][1]
            u=min(b.support(x),key=b.level_of_var); lo,hi=b.let({u:False},x),b.let({u:True},x)
            both=P(lo&hi); r=set(both)
            for side,bit in((lo,False),(hi,True)):
                for p in P(side):
                    if not any(q<=p for q in both): r.add(p|{(u[2:],bit)})
            memo[k]=(x,frozenset(r)); return memo[k][1]
        return P(g)
    def conditions(s,v,c):
        W,S=s.sets(v); W0,S0=W,S[c]
        return {p for p in s.primes(~W0|S0) if s.b.let({'u.'+u:b for u,b in p},W0)!=s.b.false}
    def breakers(s,v,c):
        if s.verdict(v,c)['verdict']!='necessary': return None
        recs=[r for r in s.force(v) if r['kind'] in('evidence','rule')]; s.switches(); b=s.b
        W,S=s.build(recs,lambda r:b.var('s.'+r['id']) if r['kind']=='evidence' else b.true)
        ev=[r['id'] for r in recs if r['kind']=='evidence']
        N=b.forall(['u.'+u for _,u in s.un],~(W&s.f(v['suppose']))|S[c]) # necessary as a function of evidence kept
        su={frozenset(u for u,_ in p) for p in s.primes(N)}          # monotone, so primes hold only positive switches
        br={frozenset(u for u,_ in p) for p in s.primes(~N)}         # and these only negative ones: evidence removed
        L=sorted(su,key=len)
        def pack(i,used,k):
            best=k
            for j in range(i,len(L)):
                if k+len(L)-j<=best: break
                if not L[j]&used: best=max(best,pack(j+1,used|L[j],k+1))
            return best
        return br,su,pack(0,frozenset(),0)
    def change(s,a,b):
        A,SA=s.sets(a); B,SB=s.sets(b); w={c:(s.word(A,SA[c]),s.word(B,SB[c])) for c in s.c['conclusions']}
        return dict(eliminated=s.n(A&~B),reappeared=s.n(B&~A),kept=s.n(A&B),verdicts={c:x for c,x in w.items() if x[0]!=x[1]})
    def across(s,views):
        ws=[{c:s.word(W,S[c])=='necessary' for c in S} for W,S in map(s.sets,views)]; k=len(ws)
        return {c:{k:'all',0:'none'}.get(sum(w[c] for w in ws),'some') for c in s.c['conclusions']}
    def disagreement(s,a,b,c):
        if a['suppose']!=b['suppose']: raise ValueError('views must share the same supposition')
        ids=lambda v:{r['id'] for r in s.force(v) if r['kind'] in('evidence','rule')}
        A,B=ids(a),ids(b); diff=sorted(A^B); W,S=s.sets(b); goal=s.word(W,S[c]); by={r['id']:r for r in s.all}
        for k in range(len(diff)+1):
            hit=set()
            for x in combinations(diff,k):
                recs=sorted((by[i] for i in A^set(x)),key=lambda r:r['revision']); W,S=s.build(recs,lambda r:s.b.true)
                if s.word(W&s.f(a['suppose']),S[c])==goal: hit.add(frozenset(x))
            if hit: return diff,hit
        return diff,set()
    def partition(s,v,outcomes,over=None):
        W,_=s.sets(v); m=[W&s.f(o) for o in outcomes]; u=s.b.false
        for x in m:
            if u&x!=s.b.false: raise ValueError('outcomes overlap')
            u|=x
        if u!=W: raise ValueError('outcomes do not cover the possibilities')
        if not over: return [s.n(x) for x in m]
        hide=[x for _,x in s.un if x not in over]
        return [s.n(s.b.exist(['u.'+h for h in hide],x))>>len(hide) for x in m]
    def expiry(s,v,decision):
        d=next(r for r in s.c['log'] if r['id']==decision)
        base=dict(v,known=None); lim=set()
        full=[r for r in s.c['log'] if s._visible(r,base)]
        at=s.sets(dict(v,revision=d['revision']-1,known=d['known'])); first=('decision',s.word(at[0],at[1][d['basis']]))
        return [first]+[(t,s.word(*(lambda q:(q[0],q[1][d['basis']]))(s.sets(dict(v,known=t))))) for t in sorted({r['known'] for r in full if r['known']>=d['known'] and (v['known'] is None or r['known']<=v['known'])})]
    def _visible(s,r,v):
        b,top=v['branch'],v['revision'] or len(s.c['log'])
        while True:
            if r['branch']==b: return r['revision']<=top and r['id'] not in v['aside']
            p=s.c['branches'][b]
            if p is None: return False
            b,top=p[0],min(top,p[1])
