"""After comparison. Use my Forget to reach the small table Codex's method needs, without listing worlds. Then switch evidence on and off inside that table.
python3 together.py"""
import itertools,time
from pieces import Situation,TooBig
from grow import MAKE
bad=0
for name,n,worlds in(('grappling',25,'2^53'),('service',30,'2^30'),('warning',10,'2^22'),('warning',25,'2^52'),('conversation',300,'2^601')):
    m,q1,_,q2,_=MAKE[name](n); E=Situation(m); t=time.perf_counter(); told,g=E.pose(q1); keep={x for _,x in told if len(E.dom[x])>1}|({g} if len(E.dom[g])>1 else set())
    try: left=E.forget([],frozenset(keep))
    except TooBig: print(f'{name}: {worlds} worlds. Stopped. Leaving the evidence open makes the pieces too wide'); continue
    names=[x for _,x in told]; order=sorted(keep); rows=[c for c in itertools.product(*[E.dom[x] for x in order]) if all(tuple(c[order.index(x)] for x in sc) in r for sc,r in left)] # every combination of evidence and answer that some world shows
    at={x:i for i,x in enumerate(order)}; val=lambda c,x:c[at[x]] if x in at else E.dom[x][0]; flat=[([bool(val(c,x)) for x in names],bool(val(c,g))) for c in rows]; full=(1<<len(flat))-1; yes=sum(1<<i for i,(_,a) in enumerate(flat) if a); col=[sum(1<<i for i,(f,_) in enumerate(flat) if f[j]) for j in range(len(names))]; build=time.perf_counter()-t
    def switch(on):
        v=full
        for j in on: v&=col[j]
        a,b=v&yes,v&~yes; return 'open' if a and b else 'must' if a else 'ruled out' if b else 'contradiction'
    picks=[on for k in range(len(names)+1) for on in itertools.combinations(range(len(names)),k)]; t=time.perf_counter(); got=[[switch(on) for on in picks] for _ in range(500)][0]; each=(time.perf_counter()-t)/500/len(picks); fresh=Situation(m); want=[fresh.answer({**q1,'evidence':[told[j][0] for j in on]})['answer'] for on in picks]; bad+=got!=want
    print(f'{name}: {worlds} worlds become {len(flat)} rows in {build:.2f} s. Switching evidence then takes {1e6*each:.1f} microseconds. {len(picks)} selections,','all match' if got==want else 'MISMATCH')
raise SystemExit(bad)
