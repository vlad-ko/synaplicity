"""Which corrections matter only together? Added after reading Codex's H3, which showed that adding up single effects fails.
Every proof of a certain answer uses some observations. To overturn the answer, a group of withdrawals has to break every proof. So collect proofs, and look for the smallest group that breaks them all.
python3 together.py results/together.jsonl"""
import itertools,json,random,sys,time
from loaded import Loaded
from world import company,incident
from attempt import attempt
from kernel import Listed
def smallest_group(L,ask,ev,limit=6,tries=2000):
    """-> (group, proofs seen). The group is as small as possible: no smaller one breaks even the proofs collected so far."""
    g=L.g; goal=g.truth(L.say(ask,False)); L.sat.put([goal]); x=L.sat.var[goal]; names={L.sat.var[L.seen[i]]:i for i in ev}; base=L.ask(dict(ask=ask,evidence=ev))
    if base not in('must','ruled out'): return None,0
    other=-x if base=='must' else x; proofs=[]
    def breaks(k):
        """A group of at most k that touches every proof collected so far."""
        def go(group,k):
            left=next((p for p in proofs if not p&group),None)
            if left is None: return group
            if not k: return None
            for l in sorted(left):
                r=go(group|{l},k-1)
                if r is not None: return r
        return go(frozenset(),k)
    k=0
    for _ in range(tries):
        h=breaks(k)
        while h is None:
            k+=1
            if k>limit: return 'more than '+str(limit),len(proofs)
            h=breaks(k)
        if L.sat.S.solve(assumptions=[l for l in names if l not in h]+[other]): return sorted(names[l] for l in h),len(proofs)
        core=set(L.sat.S.get_core())-{other}
        for l in sorted(core): # make the proof as short as it can be
            if not L.sat.S.solve(assumptions=list(core-{l})+[other]): core&=set(L.sat.S.get_core())
        if not core: return 'nothing seen matters',len(proofs)
        proofs.append(frozenset(core))
    return 'gave up',len(proofs)
def small(seed):
    """Against trying every possible group."""
    m=company(9,seed,platforms=2,local=5); T,v,root=incident(m,seed,7); ev=list(m['evidence']); L=Loaded(m); E=Listed(m); n=bad=pairs=0
    for x in range(9):
        q=dict(ask=f'broken{x}',evidence=ev); a=E.answer(q)['answer']
        if a not in('must','ruled out'): continue
        got,_=smallest_group(L,f'broken{x}',ev,limit=len(ev)); want=next((k for k in range(1,len(ev)+1) for c in itertools.combinations(ev,k) if E.answer({**q,'evidence':[e for e in ev if e not in c]})['answer']!=a),None); n+=1; bad+=(len(got) if isinstance(got,list) else None)!=want; pairs+=want is not None and want>1
    return n,bad,pairs
def big(n,seen,seed):
    m=company(n); T,v,root=incident(m,seed,seen); ev=list(m['evidence']); L=Loaded(m); r=random.Random(seed); ms=[]; sizes={}; ex=None; flips=0
    for x in [root]+r.sample(range(n),60):
        t=time.perf_counter(); g,p=smallest_group(L,f'broken{x}',ev)
        if g is None: continue
        ms.append(1000*(time.perf_counter()-t)); k=len(g) if isinstance(g,list) else g; sizes[str(k)]=sizes.get(str(k),0)+1
        if isinstance(g,list):
            a=L.ask(dict(ask=f'broken{x}',evidence=ev)); whole=L.ask(dict(ask=f'broken{x}',evidence=[e for e in ev if e not in g])); alone=all(L.ask(dict(ask=f'broken{x}',evidence=[e for e in ev if e!=y]))==a for y in g); flips+=whole!=a and (len(g)==1 or alone)
            if len(g)>1 and (ex is None or len(g)<len(ex[1])): ex=(f'broken{x}',g)
    ms.sort(); return dict(observations=len(ev),pairs_one_could_try=len(ev)*(len(ev)-1)//2,certain_answers=len(ms),smallest_group_size=sizes,confirmed=flips,median_ms=round(ms[len(ms)//2],1),slowest_ms=round(ms[-1],1),example=ex)
if __name__=='__main__':
    f=open(sys.argv[1],'w'); R=[small(s) for s in range(150)]; row=dict(test='against every group',certain_answers=sum(a for a,_,_ in R),wrong=sum(b for _,b,_ in R),need_two_or_more=sum(c for *_,c in R)); f.write(json.dumps(row)+'\n'); print(row); assert not row['wrong']
    for n,seen in((1000,200),(10_000,200),(10_000,2000),(100_000,2000)):
        for s in(1,2): r=attempt(big,n,seen,s,seconds=90,memory=6<<30); row=dict(test='company',n=n,seed=s,error=r['error'],**(r['verdict'] or {})); f.write(json.dumps(row)+'\n'); f.flush(); print(row,flush=True)
