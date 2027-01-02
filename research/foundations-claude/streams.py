"""F4. The streams from #58, with the same questions for everyone. python3 streams.py results/streams.jsonl 201,202"""
import json,sys,time
from pieces import Situation
import memory
from symbolic import Symbolic
def run(name,kind,seed,count,size,solver=True):
    memory.SIZE[name]=size; m,qs=memory.stream(name,kind,seed,count); row=dict(domain=name,kind=kind,seed=seed,size=size,questions=count); base=None
    def go(label,f,extra=lambda:{}):
        nonlocal base
        t=time.perf_counter(); got=[f(q)['answer'] for q in qs]; row[label]=dict(seconds=round(time.perf_counter()-t,3),**extra()); base=base or got; row[label]['differs']=sum(a!=b for a,b in zip(got,base))
    go('pieces, fresh each time',lambda q:Situation(m).answer(q))
    e=Situation(m); t=time.perf_counter(); first=e.answer(qs[0]); setup=time.perf_counter()-t; go('pieces, kept results',e.answer,lambda:dict(first=round(setup,3),built=e.built,reused=e.reused,tables=len(e.data),cells=sum(len(r)*max(1,len(c)) for c,r in e.data.values())))
    if solver: z=Symbolic(m,60000); go('solver',z.answer); r=memory.Reasons(m,60000); go('solver with reasons',r.answer)
    return row
if __name__=='__main__':
    with open(sys.argv[1],'w') as f:
        for name,sizes in dict(warning=(14,30),service=(12,24),grappling=(12,40)).items():
            for k,size in enumerate(sizes):
                for kind in('sibling','new','hostile'):
                    for seed in map(int,sys.argv[2].split(',')):
                        r=run(name,kind,seed,200 if k==0 else 40,size,k==0); f.write(json.dumps(r)+'\n'); f.flush(); print(name,kind,size,{a:(b['seconds'],b['differs']) for a,b in r.items() if isinstance(b,dict)},'kept',r['pieces, kept results'],flush=True)
