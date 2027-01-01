"""Z4 after the repair, and Z3 made harder: questions whose answer has to be proved. python3 limits.py results/limits.jsonl"""
import json,random,sys,time,itertools
from loaded import Loaded
from kernel import Listed
from world import company,incident
from attempt import attempt
f=open(sys.argv[1],'w')
def put(**k): f.write(json.dumps(k)+'\n'); f.flush(); print(k,flush=True)
n=bad=0
for seed in range(400): # limits against listing every world
    r=random.Random(seed); xs=[f'x{i}' for i in range(r.randint(3,9))]; lit=lambda:(lambda x:x if r.random()<.6 else ['not',x])(r.choice(xs)); m=dict(steps=0,unknowns={x:'bool' for x in xs},rules={'r':['<=',['count',*[lit() for _ in range(r.randint(3,9))]],r.randint(0,3)]},evidence={'a':dict(says=['<=',['count',*xs],r.randint(0,3)]),'b':dict(says=['or',lit(),lit(),lit()])})
    for q in(dict(ask='r@0',evidence=['a','b']),dict(ask=lit(),evidence=['a','b']),dict(ask=r.choice(xs),evidence=['a'])): n+=1; bad+=Loaded(m).ask(q)!=Listed(m).answer(q)['answer']
put(test='limits against every world',questions=n,wrong=bad); assert not bad
def go(n,seed):
    m=company(n); T,v,root=incident(m,seed,20); m['evidence']['few']=dict(says=['<=',['count',*m['unknowns']],2]); t=time.perf_counter(); L=Loaded(m); load=time.perf_counter()-t; r=random.Random(seed); ms=[]; A={}; wrong=0
    for x in [root]+r.sample(range(n),19): t=time.perf_counter(); a=L.ask(dict(ask=f'broken{x}',evidence=list(m['evidence']))); ms.append(1000*(time.perf_counter()-t)); A[a]=A.get(a,0)+1; wrong+=a=='must' and not T[f'broken{x}'] or a=='ruled out' and T[f'broken{x}'] or a=='contradiction'
    return dict(load_s=round(load,2),median_ms=round(sorted(ms)[10],1),slowest_ms=round(max(ms),1),answers=A,wrong=wrong)
for n in(1000,10_000,100_000):
    for s in(1,2): r=attempt(go,n,s,seconds=100,memory=6<<30); put(test='at most two causes, repaired',n=n,seed=s,mib=r['rss_mib'],error=r['error'],**(r['verdict'] or {}))
def proof(n,seed,kind):
    """One thing is claimed. The constraints cannot all hold if it is false, so 'must' needs a proof."""
    r=random.Random(f'{n}{seed}{kind}'); xs=[f'x{i}' for i in range(n)]; ev={}
    if kind=='clauses':
        for i in range(int(4.6*n)): ev[f'e{i}']=dict(says=['or','claim',*[x if r.random()<.5 else ['not',x] for x in r.sample(xs,3)]])
    else: # parity: each limits whether an odd or even number of four things are true
        for i in range(int(1.1*n)):
            a=r.sample(xs,4); e=a[0]
            for y in a[1:]: e=['not',['=',e,y]]
            ev[f'e{i}']=dict(says=['or','claim',e if r.random()<.5 else ['not',e]])
    m=dict(steps=0,unknowns={'claim':'bool',**{x:'bool' for x in xs}},rules={},evidence=ev); return Loaded(m).ask(dict(ask='claim',evidence=list(ev)))
for kind,sizes in(('clauses',(100,150,200,250,300,400)),('parity',(20,30,40,50,60))):
    for n in sizes:
        R=[attempt(proof,n,s,kind,seconds=30,memory=2<<30) for s in(1,2)]; put(test='proof needed, '+kind,n=n,runs=[[x['verdict'] or x['error'],round(x['ms'])] for x in R])
        if all(x['verdict'] is None for x in R): break
