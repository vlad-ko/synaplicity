"""Exploratory follow-up. Compare the frozen first choice to exact worst-case cost."""
from functools import lru_cache
from math import inf
from route import choose

def adaptive(target,offers,loss=False):
    # A row combines one possible situation and one stable outage, if any.
    scenarios=[(t,tuple('?' if o.origin==missing else o.readings[i] for o in offers))
               for missing in [None]+(sorted({o.origin for o in offers}) if loss else [])
               for i,t in enumerate(target)]
    @lru_cache(None)
    def solve(states):
        if len({scenarios[s][0] for s in states})==1:
            return 0,None
        best=(inf,None)
        for k in range(len(offers)):
            cost=attempt(states,k)
            if cost<best[0]:
                best=(cost,k)
        return best
    def attempt(states,k):
        branches={}
        for i in states:
            branches.setdefault(scenarios[i][1][k],[]).append(i)
        # A repeated question has a constant response in its child node.
        if len(branches)==1:
            return inf
        return offers[k].cost+max(solve(tuple(v))[0] for v in branches.values())
    allrows=tuple(range(len(scenarios)))
    cost,first=solve(allrows)
    fixed=choose(target,offers,loss)
    if fixed is None:
        assert cost==inf
        return None
    def replay(states,actual):
        _,k=solve(states)
        if k is None:
            assert all(scenarios[s][0]==scenarios[actual][0] for s in states)
            return 0
        keep=tuple(s for s in states if scenarios[s][1][k]==scenarios[actual][1][k])
        return offers[k].cost+replay(keep,actual)
    assert max(replay(allrows,i) for i in allrows)==cost
    forced=attempt(allrows,offers.index(fixed[0])) if fixed else 0
    assert cost<=forced<=sum(o.cost for o in fixed)
    return cost,forced,offers[first].provider if first is not None else None

if __name__=='__main__':
    import contextlib,io
    from collections import Counter
    with contextlib.redirect_stdout(io.StringIO()):
        import test as frozen
    for title,target,rows,*_ in frozen.cases:
        offers=frozen.eligible(*frozen.directory(rows))
        print(title,adaptive(target,offers),adaptive(target,offers,True))
