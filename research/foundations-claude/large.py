"""Added after the recorded run: the solver on the larger streams, one seed. python3 large.py"""
import json,time
from pieces import Situation
import memory
from symbolic import Symbolic
with open('results/solver-large.jsonl','w') as f:
    for name,size,cnt in(('warning',30,40),('grappling',40,40),('service',24,10)):
        for kind in('sibling','new','hostile'):
            memory.SIZE[name]=size; m,qs=memory.stream(name,kind,201,cnt); row=dict(domain=name,size=size,kind=kind,questions=cnt); z=Symbolic(m,60000); r=memory.Reasons(m,60000); e=Situation(m); got={}
            for l,x in(('solver',z),('solver with reasons',r),('pieces, kept results',e)):
                t=time.perf_counter(); got[l]=[x.answer(q)['answer'] for q in qs]; row[l]=round(1000*(time.perf_counter()-t)/cnt,1)
            row['differs']=sum(len({x for x in a if x!='stopped'})>1 for a in zip(*got.values())); row['stopped']={l:g.count('stopped') for l,g in got.items()}; f.write(json.dumps(row)+'\n'); f.flush(); print(row,flush=True)
