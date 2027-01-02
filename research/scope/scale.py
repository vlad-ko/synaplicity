"""S1 to S3. Thousands of services, each built on its own, one in a hundred late. python3 scale.py seed [results file]"""
import collections,json,random,sys,time
from grants import *
ms=lambda t:1000*(time.perf_counter()-t)
def world(r,n,reads,objectors,names,late,rest):
    """Each service says two things, and its records use one or two of the statements it may read. Breadth is what it is ALLOWED to read and object to.
    The records themselves are the same whatever the breadth, so only authority changes."""
    st=[f's{i}{x}' for i in range(n) for x in 'ab']; ev=[]; c=collections.Counter(); N=len(st)
    def say(w,i,b,s=True): c[w]+=1; ev.append((w,c[w],1,i,b,s))
    quiet=set(r.sample(range(n),max(1,int(n*late)))) if late else set()
    for i in range(n):
        w=f'S{i}'; extra=random.Random(i*7+1)
        for x in 'ab':
            use=r.sample(st,int(rest)+(r.random()<rest%1)); need=[u for u in use if r.random()<.6]; un=[u for u in use if u not in need]; more=[extra.choice(st) for _ in range(reads)]; say('root',f'g{i}{x}',('grant',w,shape('say',f's{i}{x}',(),[*use,*more]),False,0,9)); say(w,x,('rule',([f's{i}{x}'],need,un)))
        two=r.sample(st,2); obj=r.random()<objectors; fire=r.random()<.1
        if obj:
            more=[extra.choice(st) for _ in range(names)]; say('root',f'o{i}',('grant',w,shape('forbid',None,two) if not names else shape('forbid',None,(),[*two,*more]),False,0,9))
            if fire: say(w,'o',('rule',(['clash'],two,[])))
        if i not in quiet: say(w,None,None)
    say('root',None,None); D=Desk(['root'],{f'S{i}' for i in range(n)}); [D.hear(e) for e in ev]; return D,st
def trial(seed,n,reads,objectors,names,late=.01,rest=.7,q=150,budget=300):
    r=random.Random(seed); t=time.perf_counter(); D,st=world(r,n,reads,objectors,names,late,rest); D.ready(1); load=ms(t); T=[]; ok=0; wait=[]; size=[]; A=collections.Counter(); un=0
    for x in r.sample(st,q):
        t=time.perf_counter(); a=D.ask(x,1,budget); T.append(ms(t)); s=a['standing']=='settled'; ok+=s; A[a['answer']]+=1; size.append(len(D.near(split(x)[0],1)[-1]))
        if not s: wait.append(len(a['waiting_for']))
    T.sort(); size.sort(); wait.sort(); return dict(services=n,records=len(D.heard),load_s=round(load/1000,1),settled=round(ok/q,3),median_ms=round(T[q//2],1),p95_ms=round(T[int(.95*q)],1),slowest_ms=round(T[-1]),relevant_rules_median=size[q//2],relevant_rules_largest=size[-1],waits_for_median=wait[len(wait)//2] if wait else None,waits_for_most=wait[-1] if wait else None,answers=dict(A))
if __name__=='__main__':
    z=int(sys.argv[1]); out=[]
    from concurrent.futures import ProcessPoolExecutor as P
    jobs=[('tight',z,5000,0,.3,0),('may read 2 more',z,5000,2,.3,0),('may read 10 more',z,5000,10,.3,0),('objects to the same 2 names, loosely',z,5000,0,.3,1),('objects to 10 more names',z,5000,0,.3,10),('broad: reads 10 more, objects to 10 more',z,5000,10,.3,10)]
    jobs+=[(f'each statement rests on {d}, {k}',z,5000,a,.3,b,.01,d) for d in(.3,.5,.9,1.2) for k,a,b in(('tight',0,0),('broad',10,10))]+[('tight, 1,000 services',z,1000,0,.3,0),('tight, 5% late',z,5000,0,.3,0,.05),('tight, 20% late',z,5000,0,.3,0,.2),('tight, nobody may object',z,5000,0,0,0),('tight, everyone may object',z,5000,0,1,0)]
    with P(2) as p:
        for j,f in [(j,p.submit(trial,*j[1:])) for j in jobs]:
            try: v=f.result()
            except Exception as e: v=dict(error=repr(e))
            out.append(dict(name=j[0],**v)); print(json.dumps(out[-1]),flush=True)
    if sys.argv[2:]: json.dump(out,open(sys.argv[2],'w'),indent=1)
