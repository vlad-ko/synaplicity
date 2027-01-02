"""Post hoc controls. No new test set. Run as a standalone process."""
import gaps,statistics,contextlib,io,time
with contextlib.redirect_stdout(io.StringIO()):
    from score import generate,freeze,replay
from itertools import combinations

def bits(rows,cost,current):
    data=[(t,sum(bit<<i for i,bit in enumerate(v))) for t,v in rows]
    pairs={x^y for (a,x),(b,y) in combinations(data,2) if a!=b}
    if not pairs:
        return ('settled',0) if rows else ('conflict',None)
    for status,n in [('current',current),('extend',len(cost))]:
        full=(1<<n)-1
        if any(p&full==0 for p in pairs):
            continue
        prices=[0]*(full+1)
        best=sum(cost[:n])
        for s in range(1,full+1):
            prices[s]=prices[s&(s-1)]+cost[(s&-s).bit_length()-1]
            if prices[s]<best and all(p&s for p in pairs):
                best=prices[s]
        return status,best
    return 'blind',None

base=gaps.cheapest
def compress(edges,cost):
    # Equivalent only on accumulated constraints. Retain every candidate in
    # the next witness search. Rebuild classes each time the constraints grow.
    reps={}
    for i in sorted(set().union(*edges),key=lambda i:(cost[i],i)):
        reps.setdefault(tuple(k for k,e in enumerate(edges) if i in e),i)
    keep=set(reps.values())
    return base([e&keep for e in edges],cost)

times=[[],[],[]]
for seed in [int(freeze[i:i+8],16) for i in (0,8,16)]:
    for rows,cost in generate(seed):
        start=time.perf_counter_ns()
        expected=bits(rows,cost,5)
        times[0].append(time.perf_counter_ns()-start)
        for k,fn in enumerate([base,compress],1):
            gaps.cheapest=fn
            start=time.perf_counter_ns()
            r=gaps.table(rows,cost,5)
            times[k].append(time.perf_counter_ns()-start)
            assert (r['status'],r['cost'])==expected
            replay(rows,r,5,cost)
print('median us, explicit masks / original / compressed',*[statistics.median(t)/1000 for t in times])
for n in (20,24,50):
    rows=[(0,[0]*(2*n))]+[(1,[int(j//2==i) for j in range(2*n)]) for i in range(n)]
    start=time.monotonic()
    r=gaps.table(rows,[1]*(2*n),2*n)
    assert r['cost']==n
    print(n,'pairs compressed seconds',round(time.monotonic()-start,6))
