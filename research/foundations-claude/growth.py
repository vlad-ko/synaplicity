"""F3. The four domains made larger. python3 growth.py results/growth.jsonl"""
import json,math,sys,time
from pieces import Situation
from grow import MAKE
from symbolic import Symbolic
SIZES=dict(warning=(10,25,50,100,200,400),service=(8,15,30,45,60),conversation=(10,30,100,300,1000),grappling=(10,25,50,100,200))
if __name__=='__main__':
    with open(sys.argv[1],'w') as f:
        for name,sizes in SIZES.items():
            pts={0:[],1:[]}
            for n in sizes:
                m,q1,w1,q2,w2=MAKE[name](n); bits=sum(1 if r=='bool' else math.log2(r[1]-r[0]+1) for r in m['unknowns'].values())
                for k,(q,w) in enumerate(((q1,w1),(q2,w2))):
                    s=Situation(m); t=time.perf_counter(); s.history(); setup=time.perf_counter()-t; t=time.perf_counter(); a=s.answer(q)['answer']; ask=time.perf_counter()-t; t=time.perf_counter(); s.answer(q); again=time.perf_counter()-t; row=dict(domain=name,n=n,question=k,worlds=f'2^{bits:.0f}',answer=a,as_expected=w in('either',a),setup=round(setup,3),ask=round(ask,3),same_question_again=round(again,3),things=len(s.kids),widest=s.widest,cells=s.cells)
                    if n<=30: z=Symbolic(m,60000); t=time.perf_counter(); b=z.answer(q)['answer']; row['solver']=round(time.perf_counter()-t,3) if b!='stopped' else None; assert b in(a,'stopped')
                    pts[k].append((math.log(len(s.kids)),math.log(setup+ask))); f.write(json.dumps(row)+'\n'); f.flush(); print(row,flush=True)
            for k,p in pts.items(): # slope of time against the number of pieces
                p=p[1:]; x=sum(a for a,_ in p)/len(p); y=sum(b for _,b in p)/len(p); print(name,k,'time grows as pieces to the power',round(sum((a-x)*(b-y) for a,b in p)/sum((a-x)**2 for a,_ in p),2),flush=True)
