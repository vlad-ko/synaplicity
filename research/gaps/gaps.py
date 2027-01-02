"""Exact fixed observation sets. Minimize cost inside the first sufficient catalogue."""
import itertools as it

def cheapest(edges,cost):
    best=None
    def visit(chosen,left,spent):
        nonlocal best
        if best and spent>=best[0]:
            return
        if not left:
            best=(spent,chosen)
            return
        edge=min(left,key=len)
        for i in sorted(edge,key=lambda i:(cost[i],i)):
            visit(chosen+[i],[e for e in left if i not in e],spent+cost[i])
    visit([],edges,0)
    return best[1]

def plan(witness,cost,current):
    # witness(indices) returns two row ids and their full reading vectors, or None.
    gaps=[]
    calls=0
    for status,n in [('current',current),('extend',len(cost))]:
        edges=[]
        while True:
            chosen=cheapest(edges,cost)
            pair=witness(chosen)
            calls+=1
            if pair is None:
                return {'status':status if chosen else 'settled','cost':sum(cost[i] for i in chosen),
                        'checks':chosen,'gaps':gaps,'calls':calls}
            a,b,x,y=pair
            edge={i for i in range(n) if x[i]!=y[i]}
            if not edge:
                gaps.append((n,a,b))
                break
            edges.append(edge)
    return {'status':'blind','cost':None,'checks':[],'gaps':gaps,'calls':calls}

def table(rows,cost,current):
    if not rows:
        return dict(status='conflict',cost=None,checks=[],gaps=[],calls=0)
    def witness(indices):
        seen={}
        for j,(target,v) in enumerate(rows):
            key=tuple(v[i] for i in indices)
            k=seen.setdefault(key,j)
            if rows[k][0]!=target:
                return k,j,rows[k][1],v
    return plan(witness,cost,current)

def oracle(rows,cost,current):
    if not rows:
        return 'conflict',None
    if len({a for a,v in rows})==1:
        return 'settled',0
    for status,n in [('current',current),('extend',len(cost))]:
        sets=it.chain.from_iterable(it.combinations(range(n),k) for k in range(n+1))
        for subset in sorted(sets,key=lambda s:sum(cost[i] for i in s)):
            groups=[{tuple(v[i] for i in subset) for a,v in rows if a==t} for t in [0,1]]
            if groups[0].isdisjoint(groups[1]):
                return status,sum(cost[i] for i in subset)
    return 'blind',None

def greedy(rows,cost,n):
    remaining=[{i for i in range(n) if x[i]!=y[i]}
               for (a,x),(b,y) in it.combinations(rows,2) if a!=b]
    spent=0
    while remaining:
        j=max(range(n),key=lambda i:sum(i in e for e in remaining)/cost[i])
        assert any(j in e for e in remaining)
        spent+=cost[j]
        remaining=[e for e in remaining if j not in e]
    return spent
