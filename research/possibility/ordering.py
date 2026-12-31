"""Ways to choose the internal order of unknowns, using only which unknowns appear together in records."""
import random
from case import names
def scopes(c): return [sorted(names(r['says'])) for r in c['log'] if r['kind']=='evidence']
def width(c):
    """Upper bound on treewidth of the interaction graph, by min-fill. Low means the case comes apart into small pieces."""
    nb={u:set() for u in c['unknowns']}
    for s in scopes(c):
        for u in s: nb[u]|=set(s)-{u}
    w=0
    while nb:
        u=min(nb,key=lambda x:(sum(1 for a in nb[x] for b in nb[x] if a<b and b not in nb[a]),len(nb[x]),x)); w=max(w,len(nb[u]))
        for a in nb[u]: nb[a]|=nb[u]-{a}; nb[a].discard(u)
        del nb[u]
    return w
def cost(order,sc): # crossing scopes at each cut; the diagram's size grows with the exponential of this
    pos={u:i for i,u in enumerate(order)}; d=[0]*(len(order)+1)
    for s in sc:
        if len(s)>1: p=[pos[u] for u in s]; d[min(p)]+=1; d[max(p)]-=1
    t=cur=0
    for x in d: cur+=x; t+=2.0**min(cur,900)
    return t
def tree(c):
    from layout import learned
    return learned(c)
def gravity(order,sc,rounds=60): # move each unknown towards the middle of the records that mention it
    use={u:[] for u in order}
    for i,s in enumerate(sc):
        for u in s: use[u].append(i)
    best=(cost(order,sc),order)
    for _ in range(rounds):
        pos={u:i for i,u in enumerate(order)}; mid=[sum(pos[u] for u in s)/len(s) for s in sc]
        order=sorted(order,key=lambda u:sum(mid[i] for i in use[u])/len(use[u]) if use[u] else pos[u]); k=cost(order,sc)
        if k<best[0]: best=(k,order)
    return best
def improved(c,seed=0):
    """Try several starting points, smooth each, keep the one with the lowest predicted cost."""
    sc=scopes(c); g=random.Random(seed); starts=[tree(c),list(c['unknowns'])]
    for _ in range(4): o=list(c['unknowns']); g.shuffle(o); starts.append(o)
    return min(gravity(o,sc) for o in starts)[1]
