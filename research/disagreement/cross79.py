"""Run with PYTHONPATH pointing to #79 research/collaborate at dffa3bc."""
import json
from pathlib import Path
from itertools import combinations, product
from reasons import Reasons, Live

cases=json.loads(Path(__file__).with_name('cases.json').read_text())
states=edges=conflicts=0
for title,worlds,raw,*_ in cases:
    rules=Reasons()
    sources=sorted({s for _,deps,_ in raw for s in deps.split()})
    for w in worlds:
        for _,deps,allowed in raw:
            if w not in allowed.split():
                rules.add('exclude:'+w,deps.split())
    rules.add('conflict',['exclude:'+w for w in worlds])
    def possible(on):
        return [w for w in worlds if all(w in allowed.split() for _,deps,allowed in raw if set(deps.split())<=on)]
    for n in range(len(sources)+1):
        for subset in combinations(sources,n):
            on=set(subset)
            live=Live(rules,subset)
            def check(active):
                left=possible(active)
                assert [w for w in worlds if not live.holds('exclude:'+w)]==left
                assert live.holds('conflict')==(not left)
            check(on)
            states+=1
            if not possible(on):
                conflicts+=1
                assert set(rules.without('conflict',subset))=={s for s in on if possible(on-{s})}
            for s in subset:
                live.set(s,False)
                check(on-{s})
                live.set(s,True)
                check(on)
                edges+=1
print('states, conflicts, withdrawals with restoration:',states,conflicts,edges)
# New exploratory test. Known dates are positive facts. Missing dates give no fact.
for size in (2,7,31):
    r=Reasons()
    for a,b in product(range(size),repeat=2):
        r.add('same' if a==b else 'different',[f'a{a}',f'b{b}'])
    for a,b in product(range(-1,size),repeat=2):
        on=[f'a{a}',f'b{b}']
        live=Live(r,on)
        for goal,equal in [('same',True),('different',False)]:
            assert live.holds(goal)==(min(a,b)>=0 and (a==b)==equal)
        live.set(f'a{a}',False)
        assert not live.holds('same') and not live.holds('different')
    print(size,'dates,',len(r.head),'rules,',(size+1)**2,'cases')
