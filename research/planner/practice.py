"""Practice cases, made before seeing any hidden ones. Each returns (name, dense?, model, question)."""
import random
def lits(r,xs,k): return [x if r.random()<.5 else ['not',x] for x in r.sample(xs,min(k,len(xs)))]
def dense_clauses(r,n,ratio=None): # everything touches everything
    xs=[f'x{i}' for i in range(n)]; m=dict(steps=0,unknowns={x:'bool' for x in xs},rules={},evidence={f'e{i}':dict(says=['or',*lits(r,xs,3)]) for i in range(int((ratio or r.choice([1.5,3,4,4.3]))*n))}); return m,dict(ask=['or',*lits(r,xs,2)],evidence=list(m['evidence']))
def dense_count(r,n): # limits on many overlapping groups
    xs=[f'x{i}' for i in range(n)]; ev={}
    for i in range(n//2): g=r.sample(xs,min(n,6)); k=r.randint(2,4); ev[f'e{i}']=dict(says=[*r.choice([['<=',k],['<=']]),['count',*g]] if 0 else (['<=',['count',*g],k] if r.random()<.5 else ['<=',k-1,['count',*g]]))
    return dict(steps=0,unknowns={x:'bool' for x in xs},rules={},evidence=ev),dict(ask=['<=',n//2,['count',*xs]] if r.random()<.5 else r.choice(xs),evidence=list(ev))
def dense_parity(r,n): # the classic hard shape
    xs=[f'x{i}' for i in range(n)]; ev={}
    for i in range(int(n*.9)):
        a=r.sample(xs,min(n,4)); e=a[0]
        for y in a[1:]: e=['not',['=',e,y]]
        ev[f'e{i}']=dict(says=e if r.random()<.5 else ['not',e])
    return dict(steps=0,unknowns={x:'bool' for x in xs},rules={},evidence=ev),dict(ask=r.choice(xs),evidence=list(ev))
def dense_time(r,n): # a tangled network evolving
    xs=[f'x{i}' for i in range(n)]; T=r.randint(2,5); R={}; 
    for x in xs: a=r.sample(xs,3); R['s'+x]=r.choice([['or',['and',['was','s'+a[0]],['not',['was','s'+a[1]]]],['was','s'+a[2]]],['=',['was','s'+a[0]],['or',['was','s'+a[1]],['was','s'+a[2]]]],['<=',2,['count',*[['was','s'+b] for b in a]]]])
    m=dict(steps=T,unknowns={x:'bool' for x in xs},rules=R,start={'s'+x:x for x in xs},evidence={f'e{i}':dict(says=f's{x}@{r.randint(1,T)}' if r.random()<.5 else ['not',f's{x}@{r.randint(1,T)}']) for i,x in enumerate(r.sample(xs,max(1,n//4)))})
    return m,dict(ask=f's{r.choice(xs)}@{T}',evidence=list(m['evidence']),change={'from':1,'set':{'s'+r.choice(xs):r.random()<.5}})
def chain(r,n): # each thing depends on the one before
    xs=[f'x{i}' for i in range(n)]; R={'l0':'x0'}
    for i in range(1,n): R[f'l{i}']=r.choice([['or',f'l{i-1}',f'x{i}'],['and',f'l{i-1}',f'x{i}'],['=',f'l{i-1}',f'x{i}'],['if',f'x{i}',f'l{i-1}',['not',f'l{i-1}']]])
    ev={f'e{i}':dict(says=r.choice([f'l{i}@0',['not',f'l{i}@0']])) for i in r.sample(range(n),max(1,n//5))}; return dict(steps=0,unknowns={x:'bool' for x in xs},rules=R,evidence=ev),dict(ask=f'l{n-1}@0',evidence=list(ev),**({'change':{'from':0,'set':{f'l{n//2}':['not',f'l{n//2-1}']}}} if r.random()<.5 else {}))
def queue(r,n): # a level that rises and falls
    m=dict(steps=n,unknowns={f'in{i}':'bool' for i in range(n)},rules={'t':['+',['was','t'],1],'q':['max',0,['min',12,['-',['+',['was','q'],['if',['or',*[['and',['=','t',i+1],f'in{i}'] for i in range(n)]],3,0]],1]]],'high':['or',['was','high'],['<',r.randint(4,9),'q']]},start=dict(t=0,q=0,high=False),evidence={'some':dict(says=['<=',r.randint(1,n//2),['count',*[f'in{i}' for i in range(n)]]]),'end':dict(says=['<=',f'q@{n}',r.randint(0,6)])}); return m,dict(ask=f'high@{n}',evidence=['some','end'],change={'from':max(1,n//3),'set':{'q':['max',0,['-',['was','q'],1]]}} if r.random()<.5 else None)
def grown(r,n):
    from grow import MAKE
    name=r.choice(['warning','service','conversation','grappling']); m,q1,_,q2,_=MAKE[name](max(3,n//2)); return m,r.choice([q1,q2])
def watcher(r,n):
    m=dict(steps=0,unknowns={'h':'bool',**{f'off{i}':'bool' for i in range(n)}},rules={f's{i}':['if',f'off{i}',['not','h'],'h'] for i in range(n)},sees={'w':[f's{i}' for i in range(n)]},evidence={'same':dict(says=['and',*[f's{i}@0' for i in range(n)]]),'few':dict(says=['<=',['count',*[f'off{i}' for i in range(n)]],n//3])}); return m,dict(ask=['knows','w',0,['or','h',['<=',n//3,['count',*[f'off{i}' for i in range(n)]]]]],evidence=r.choice([['same'],['few'],['same','few']]))
def knowing(r,n): # a tangle of knowledge
    xs=[f'x{i}' for i in range(n)]; R={f'v{i}':r.choice([['or',*lits(r,xs,3)],['<=',2,['count',*r.sample(xs,min(n,4))]]]) for i in range(n)}; m=dict(steps=0,unknowns={x:'bool' for x in xs},rules=R,sees={p:[f'v{i}' for i in r.sample(range(n),max(2,n//3))]+r.sample(xs,1) for p in 'ab'},evidence={f'e{i}':dict(says=r.choice([f'v{i}@0',['not',f'v{i}@0']])) for i in r.sample(range(n),max(1,n//4))}); i=r.choice(xs); return m,dict(ask=r.choice([['knows','a',0,i],['knows','a',0,['not',['knows','b',0,i]]],['or',['knows','a',0,i],['knows','b',0,['not',i]]]]),evidence=list(m['evidence']))
SPARSE=(chain,queue,grown); DENSE=(dense_clauses,dense_count,dense_parity,dense_time,knowing,watcher)
def cases(seed,sizes=(4,6,8,10,12,14,16,18,20,24,28,32,40,60),each=1):
    for f in SPARSE+DENSE:
        for n in sizes:
            for k in range(each):
                r=random.Random(f'{f.__name__}{n}{k}{seed}'); m,q=f(r,n); q={a:b for a,b in q.items() if b is not None}
                if r.random()<.4: # things that turn out not to matter
                    z=[f'z{i}' for i in range(r.choice([5,15,40]))]; m['unknowns'].update({x:'bool' for x in z}); m['evidence']['aside']=dict(says=['or',*z[:4]]); q['evidence']=q['evidence']+['aside']
                yield f'{f.__name__}-{n}-{k}',f in DENSE,m,q
