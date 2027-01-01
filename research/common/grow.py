"""The four domains made larger in the direction each one grows, and the time to answer. sql lists every world, frontier is the careful SQL version, symbolic never lists them. 60 seconds or 5 million worlds each.
python3 grow.py results/grow.jsonl"""
import json,sys,time,multiprocessing as mp
def warning(n): # n reporting stations, each with its own radar that may fail or may only copy the feed
    R={'feed':['or','threat','drill'],**{f'screen{i}':['if',f'copy{i}','feed',['or','threat',f'fault{i}']] for i in range(n)},'origins':['count',['or',*[['and',f'screen{i}',f'copy{i}'] for i in range(n)]],*[['and',f'screen{i}',['not',f'copy{i}']] for i in range(n)]]}
    m=dict(steps=0,unknowns={'threat':'bool','drill':'bool',**{f'{k}{i}':'bool' for i in range(n) for k in('fault','copy')}},rules=R,sees={'officer':[f'screen{i}' for i in range(n)]},evidence={'lit':dict(says=['and',*[f'screen{i}@0' for i in range(n)]]),'calm':dict(says=['not','threat']),'sound':dict(says=['<=',['count',*[f'fault{i}' for i in range(n)]],1])})
    return m,dict(ask=['<=','origins@0',2],evidence=['lit','calm','sound']),'must',dict(ask='threat',evidence=['lit']),'open'
def service(n): # a chain of n services, each of which may have a bad release. A slow one fills the queue of the one before it
    R={}; start={}
    for i in range(n): load=3 if i==n-1 else ['if',['<',3,['was',f'queue{i+1}']],4,3]; R[f'queue{i}']=['min',20,['max',0,['-',['+',['was',f'queue{i}'],load],['if',['and',f'bad{i}',['not',f'rolled{i}']],1,4 if i==n-1 else 3]]]]; R[f'rolled{i}']=False; start[f'queue{i}']=0
    m=dict(steps=n+4,unknowns={f'bad{i}':'bool' for i in range(n)},rules=R,start=start,sees={},evidence={'far':dict(says=['and',*[['not',f'bad{i}'] for i in range(n-1)]]),'last':dict(says=f'bad{n-1}')})
    return m,dict(ask=['<',0,f'queue0@{n+4}'],evidence=['far','last']),'either',dict(ask=['<',3,f'queue0@{n+4}'],evidence=[]),'open'
def conversation(n): # n friends in a room, some of whom heard the custom while others watched
    R={}; 
    for i in range(n): R[f'memory{i}']=['if',f'heard{i}',['if','custom',2,1],0]; R[f'view{i}']=['if',f'watched{i}',['if',f'heard{(i+1)%n}',2,1],0]
    m=dict(steps=0,unknowns={'custom':'bool',**{f'{k}{i}':'bool' for i in range(n) for k in('heard','watched')}},rules=R,sees={f'p{i}':[f'memory{i}',f'view{i}'] for i in range(n)},evidence={'all-heard':dict(says=['and','custom',*[f'heard{i}' for i in range(n)]]),'all-watched':dict(says=['and',*[f'watched{i}' for i in range(n)]])})
    return m,dict(ask=['knows','p0',0,['knows','p1',0,'custom']],evidence=['all-heard','all-watched']),'must',dict(ask=['knows','p0',0,['knows','p1',0,'custom']],evidence=['all-heard']),'open'
def grappling(n): # n exchanges. Each time the partner may answer light or heavy pressure differently
    R={'hip':['was','hip'],'heavy':['<=',10,'hip'],'moment':['+',['was','moment'],1]}; pick='light0'
    R['posted']=['or',*[['and',['=',['was','moment'],i],['if',['was','heavy'],f'heavy{i}',f'light{i}']] for i in range(n)]]; R['lean']=['if','posted',0,['min',6,['+',['was','lean'],2]]]; R['best']=['max',['was','best'],['if','heavy','lean',0]]
    m=dict(steps=n,unknowns={'hip0':[6,12],**{f'{k}{i}':'bool' for i in range(n) for k in('light','heavy')}},rules=R,start=dict(moment=0,hip='hip0',posted=False,lean=0,best=0),sees={},evidence={'at8':dict(says=['=','hip0',8]),'posts':dict(says=['and',*[f'light{i}' for i in range(n)]]),'lifts-twice':dict(says=['and',['not',f'heavy{n-1}'],['not',f'heavy{n-2}']])})
    ch={'from':1,'set':{'hip':['+','hip0',2]}}; return m,dict(ask=['<=',4,f'best@{n}'],evidence=['at8','posts','lifts-twice'],change=ch),'must',dict(ask=['<=',4,f'best@{n}'],evidence=['at8','posts'],change=ch),'open'
MAKE=dict(warning=warning,service=service,conversation=conversation,grappling=grappling)
def work(out,how,name,n,which):
    from kernel import Listed; from symbolic import Symbolic; from relational import Relational,Frontier
    x=MAKE[name](n); m=x[0]; q=x[1+2*which]; e=(Symbolic(m,60000) if how=='symbolic' else Relational(m) if how=='sql' else Frontier(m) if how=='frontier' else Listed(m)); t=time.perf_counter(); a=e.answer(q)['answer']; out.put((a,time.perf_counter()-t))
def timed(*a):
    c=mp.get_context('fork'); out=c.Queue(); p=c.Process(target=work,args=(out,*a)); p.start()
    try: r=out.get(timeout=60)
    except Exception: r=('stopped',60.0)
    p.terminate(); p.join(); return r
if __name__=='__main__':
    with open(sys.argv[1],'w') as f:
        for name,sizes in dict(warning=(3,5,7,9,10,15,25),service=(4,8,12,16,18,22,30),conversation=(2,4,6,8,10,16,30),grappling=(3,5,7,9,10,15,25)).items():
            dead=set()
            for n in sizes:
                m,q1,w1,q2,w2=MAKE[name](n); size=1
                for r in m['unknowns'].values(): size*=2 if r=='bool' else r[1]-r[0]+1
                for which,want in((0,w1),(1,w2)):
                    row=dict(domain=name,n=n,worlds=size,question=which,times={}); got={}
                    for how in('sql','frontier','symbolic'):
                        if (how,which) in dead: row['times'][how]=None; continue
                        a,t=timed(how,name,n,which); row['times'][how]=round(t,3) if a!='stopped' else None; got[how]=a
                        if a=='stopped': dead.add((how,which))
                    real={a for a in got.values() if a!='stopped'}; assert len(real)<=1,(name,n,which,got); row['answer']=real.pop() if real else 'stopped'; row['as_expected']=want in('either',row['answer']); f.write(json.dumps(row)+'\n'); f.flush(); print(row,flush=True)
