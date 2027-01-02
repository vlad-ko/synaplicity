"""Where finding the smallest group gets hard. Every statement holds if any two of its three parts do. python3 hard.py [results file]"""
import json,os,random,sys,time
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../planner']
from reasons import Reasons
from attempt import attempt
def one(kind,size,seed,what):
    r=random.Random(seed); R=Reasons(); on=[]
    if kind=='tree': # separate branches
        def node(d,n):
            if d==0: on.append(n); return n
            k=[node(d-1,n+c) for c in 'abc']; [R.add(n,p) for p in((k[0],k[1]),(k[1],k[2]),(k[0],k[2]))]; return n
        node(size,'g')
    else: # shared: each layer draws on the same pool below
        on=[f'e{i}' for i in range(size)]; low=on
        for a in range(6):
            up=[f's{a}.{i}' for i in range(size)]
            for x in up: k=r.sample(low,3); [R.add(x,p) for p in((k[0],k[1]),(k[1],k[2]),(k[0],k[2]))]
            low=up
        R.add('g',low[:1])
    t=time.perf_counter(); b=R.breaks('g',on) if what=='breaks' else R.builds('g',[],on); return dict(group=len(b),ms=round(1000*(time.perf_counter()-t)))
if __name__=='__main__':
    out=[]
    for kind,sizes in(('tree',(2,3,4,5)),('shared',(10,20,40,80))):
        for n in sizes:
            for what in('breaks','builds'):
                a=attempt(one,kind,n,1,what,seconds=20,memory=3<<30); out.append(dict(kind=kind,size=n,records=3**n if kind=='tree' else n,what=what,result=a['verdict'] or a['error'])); print(json.dumps(out[-1]),flush=True)
    if sys.argv[1:]: json.dump(out,open(sys.argv[1],'w'),indent=1)
