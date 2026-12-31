"""Independent checker. Enumerates every world as a row of a truth table. Limit about 22 unknowns."""
import numpy as np
from itertools import combinations, product
class Brute:
    def __init__(s,case):
        s.c=case; n=len(case['unknowns']); idx=np.arange(1<<n,dtype=np.uint32)
        s.col={u:((idx>>i)&1).astype(bool) for i,u in enumerate(case['unknowns'])}; s.n=n; s.size=1<<n
    def f(s,x):
        if isinstance(x,bool): return np.full(s.size,x)
        if isinstance(x,str): return s.col[x]
        op,a=x[0],[s.f(y) for y in x[1:]]
        if op=='and': return np.logical_and.reduce(a) if a else np.full(s.size,True)
        if op=='or': return np.logical_or.reduce(a) if a else np.full(s.size,False)
        if op=='not': return ~a[0]
        if op=='xor': return np.logical_xor.reduce(a)
        if op=='iff': return a[0]==a[1]
        if op=='implies': return ~a[0]|a[1]
        if op=='one': return np.sum(a,axis=0)==1
    def visible(s,v):
        limits={}; b,lim=v['branch'],v['revision'] or 10**9
        while b: 
            limits[b]=lim; p=s.c['branches'][b]
            if p: lim=min(lim,p[1])
            b=p and p[0]
        return [r for r in s.c['log'] if r['branch'] in limits and r['revision']<=limits[r['branch']]
                and (v['known'] is None or r['known']<=v['known']) and r['id'] not in v['aside']]
    def force(s,v):
        rec=s.visible(v); by={}
        for r in rec:
            if r['kind']=='withdraw': by.setdefault(r['target'],[]).append(r['id'])
        def ok(i): return not any(ok(w) for w in by.get(i,[]))
        return [r for r in rec if ok(r['id'])]
    def sets(s,rec,suppose=True):
        W=s.f(suppose).copy(); sup={c:np.zeros(s.size,bool) for c in s.c['conclusions']}; live={r['id'] for r in rec}
        for r in rec:
            if r['kind']=='evidence': W&=s.f(r['says'])
        def once():
          for r in rec:
            if r['kind']!='rule': continue
            t=np.ones(s.size,bool)
            for x in r['when']:
                t&= sup[x[1:]] if x[0]=='=' else (x[1:] in live) if x[0]=='@' else ~s.col[x[1:]] if x[0]=='!' else s.col[x]
            sup[r['for']]|=t
        s.settle(once,sup); return W,sup
    @staticmethod
    def settle(once,sup):
        while True:
            before=sum(int(np.sum(x)) for x in sup.values()); once()
            if sum(int(np.sum(x)) for x in sup.values())==before: return
    @staticmethod
    def word(W,S):
        n=int(W.sum()); k=int((W&S).sum())
        return 'contradiction' if n==0 else 'necessary' if k==n else 'possible' if k else 'unsupported'
    def verdict(s,v,c):
        W,S=s.sets(s.force(v),v['suppose']); return dict(verdict=s.word(W,S[c]),worlds=int(W.sum()),supporting=int((W&S[c]).sum()))
    def conditions(s,v,c): # exhaustive over 3^n partial settings, small n only
        W,S=s.sets(s.force(v),v['suppose']); S=S[c]; out=[]; un=s.c['unknowns']
        for size in range(s.n+1):
            for vs in combinations(range(s.n),size):
                for bits in product([False,True],repeat=size):
                    t=dict(zip(vs,bits))
                    if any(all(t.get(a)==b for a,b in o.items()) for o in out): continue
                    m=W.copy()
                    for a,b in t.items(): m&= s.col[un[a]]==b
                    if m.any() and not (m&~S).any(): out.append(t)
        return {frozenset((un[a],b) for a,b in o.items()) for o in out}
    def check_conditions(s,v,c,conds): # sound, minimal, and together covering every supporting world
        W,S=s.sets(s.force(v),v['suppose']); S=S[c]; cover=np.zeros(s.size,bool)
        cols={u:s.col[u][W] for u in s.c['unknowns']}; S=S[W]; W=np.ones(len(S),bool); cover=np.zeros(len(S),bool)
        def m(t):
            x=W.copy()
            for a,b in t: x&= cols[a]==b
            return x
        for t in conds:
            x=m(t); assert x.any() and not (x&~S).any()
            for lit in t: assert (m(t-{lit})&~S).any()
            cover|=x
        assert (cover==(W&S)).all(); return True
    def breakers(s,v,c):
        """Exhaustive over every subset of evidence. Worlds that look identical to the evidence and rules are merged first."""
        if s.verdict(v,c)['verdict']!='necessary': return None
        rec=s.force(v); ev=[r for r in rec if r['kind']=='evidence']; ru=[r for r in rec if r['kind']=='rule']; bit={r['id']:i for i,r in enumerate(ev)}
        W=s.f(v['suppose']); lits=sorted({x.lstrip('!') for r in ru for x in r['when'] if x[0] not in '=@'})
        table=np.stack([s.f(r['says'])[W] for r in ev]+[s.col[u][W] for u in lits],1); rows=np.unique(table,axis=0)
        S=np.arange(1<<len(ev),dtype=np.uint32); has=lambda i:((S>>i)&1).astype(bool); nec=np.ones(S.size,bool)
        # A world refutes a kept set when that set contains none of the evidence it violates. Among worlds the rules cannot
        # tell apart, one violating strictly more evidence refutes strictly fewer sets, so only the least-violating are needed.
        groups={}
        for row in rows: groups.setdefault(tuple(row[len(ev):]),[]).append((sum(1<<i for i in range(len(ev)) if not row[i]),row))
        need=[]
        for g in groups.values():
            g.sort(key=lambda x:bin(x[0]).count('1')); keep=[]
            for bad,row in g:
                if not any(k&bad==k for k,_ in keep): keep.append((bad,row))
            need+=keep
        for bad,row in need:
            val=dict(zip(lits,row[len(ev):])); sup={k:np.zeros(S.size,bool) for k in s.c['conclusions']}
            def once():
              for r in ru:
                t=np.ones(S.size,bool)
                for x in r['when']:
                    t&= sup[x[1:]] if x[0]=='=' else (has(bit[x[1:]]) if x[1:] in bit else False) if x[0]=='@' else (not val[x[1:]]) if x[0]=='!' else bool(val[x])
                sup[r['for']]|=t
            s.settle(once,sup)
            nec&= ~(((S&bad)==0)&~sup[c])
        full=(1<<len(ev))-1; ids=lambda m:frozenset(r['id'] for r in ev if m>>bit[r['id']]&1)
        smaller=np.zeros(S.size,bool); larger=np.zeros(S.size,bool)
        for i in range(len(ev)):
            assert not (nec[S&~np.uint32(1<<i)]&~nec[S|(1<<i)]).any(), 'monotone property violated'
            smaller|=has(i)&nec[S&~np.uint32(1<<i)]; larger|=~has(i)&~nec[S|(1<<i)]
        su={ids(int(m)) for m in S[nec&~smaller]}; br={ids(full&~int(m)) for m in S[~nec&~larger]}
        best=0
        for k in range(1,len(su)+1):
            if any(sum(map(len,p))==len(frozenset().union(*p)) for p in combinations(su,k)): best=k
            else: break
        return br,su,best
    def change(s,a,b):
        A,SA=s.sets(s.force(a),a['suppose']); B,SB=s.sets(s.force(b),b['suppose'])
        return dict(eliminated=int((A&~B).sum()),reappeared=int((B&~A).sum()),kept=int((A&B).sum()),
          verdicts={c:(s.word(A,SA[c]),s.word(B,SB[c])) for c in s.c['conclusions'] if s.word(A,SA[c])!=s.word(B,SB[c])})
    def across(s,views):
        t=[{c:s.verdict(v,c)['verdict']=='necessary' for c in s.c['conclusions']} for v in views]
        return {c:'all' if all(x[c] for x in t) else 'some' if any(x[c] for x in t) else 'none' for c in s.c['conclusions']}
    def disagreement(s,a,b,c):
        if a['suppose']!=b['suppose']: raise ValueError('views must share the same supposition')
        A={r['id']:r for r in s.force(a)}; B={r['id']:r for r in s.force(b)}
        keep=lambda d:{i:r for i,r in d.items() if r['kind'] in('evidence','rule')}
        A,B=keep(A),keep(B); diff=sorted(set(A)^set(B)); al={**A,**B}; recs=sorted(al.values(),key=lambda r:r['revision'])
        # Worlds failing evidence common to both views can never matter. Merge the rest by what the records can see.
        base=s.f(a['suppose']).copy()
        for i in set(A)&set(B):
            if al[i]['kind']=='evidence': base&=s.f(al[i]['says'])
        evd=[r for r in recs if r['kind']=='evidence' and r['id'] in diff]; lits=sorted({x.lstrip('!') for r in recs if r['kind']=='rule' for x in r['when'] if x[0] not in '=@'})
        cols=[s.f(r['says'])[base] for r in evd]+[s.col[u][base] for u in lits]
        T=np.unique(np.stack(cols,1),axis=0) if cols else np.zeros((int(base.any()),0),bool); says={r['id']:T[:,i] for i,r in enumerate(evd)}; val={u:T[:,len(evd)+i] for i,u in enumerate(lits)}
        def w(ids):
            W=np.ones(len(T),bool); sup={k:np.zeros(len(T),bool) for k in s.c['conclusions']}
            for i in ids:
                if i in says: W&=says[i]
            def once():
              for r in recs:
                if r['kind']!='rule' or r['id'] not in ids: continue
                t=np.ones(len(T),bool)
                for x in r['when']: t&= sup[x[1:]] if x[0]=='=' else (x[1:] in ids) if x[0]=='@' else ~val[x[1:]] if x[0]=='!' else val[x]
                sup[r['for']]|=t
            s.settle(once,sup); return s.word(W,sup[c])
        goal=s.verdict(b,c)['verdict']
        for k in range(len(diff)+1):
            hit=[frozenset(x) for x in combinations(diff,k) if w(set(A)^set(x))==goal]
            if hit: return diff,set(hit)
        return diff,set()
    def partition(s,v,outcomes,over=None):
        W,_=s.sets(s.force(v),v['suppose']); m=[W&s.f(o) for o in outcomes]
        if (np.sum(m,axis=0)!=W).any(): raise ValueError('outcomes do not partition the possibilities')
        if not over: return [int(x.sum()) for x in m]
        return [len({tuple(z) for z in np.stack([s.col[u][x] for u in over],1)}) if x.any() else 0 for x in m]
    def expiry(s,v,decision):
        d=next(r for r in s.c['log'] if r['id']==decision)
        ts=sorted({r['known'] for r in s.visible(v) if r['known']>=d['known']})
        line=[(t,s.verdict({**v,'known':t},d['basis'])['verdict']) for t in ts]
        pin={**v,'revision':d['revision']-1,'known':d['known']}
        return [('decision',s.verdict(pin,d['basis'])['verdict'])]+line
