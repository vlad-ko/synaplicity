"""R14. Inputs are already scoped to authorized reports about the same claim."""
import itertools as it
import functools
import json
import math
import random
from collections import Counter,defaultdict

FREEZE='2938d66ae57283fab5d7a4958e5e4308982ed19e'
SEEDS=[int(FREEZE[i:i+8],16) for i in (0,8,16)]

def explanation(reports,answer):
    # To keep this answer, each opposing report needs one possible fault.
    edges=frozenset(frozenset(e) for _,v,e in reports if v!=answer)
    @functools.lru_cache(None)
    def solve(left):
        if not left:
            return ()
        edge=min(left,key=lambda e:(len(e),sorted(map(repr,e))))
        options=[(f,)+solve(frozenset(e for e in left if f not in e)) for f in sorted(edge,key=repr)]
        return min(options,key=lambda seq:(len(seq),tuple(map(repr,seq))))
    return solve(edges)

def evaluate(reports,budget=1):
    if budget<0 or any(v not in (0,1) or not e for _,v,e in reports):
        raise ValueError('expect binary readings and at least one potential fault per source')
    support=[explanation(reports,v) for v in (0,1)]
    low,high=map(len,support)
    result={(True,True):'open',(False,False):'conflict',
            (True,False):'no',(False,True):'yes'}[low<=budget,high<=budget]
    return low,high,result

def brute(reports,budget):
    possible=set()
    best=[math.inf,math.inf]
    faults=sorted({x for _,_,edge in reports for x in edge},key=repr)
    for size in range(len(faults)+1):
        for bad in it.combinations(faults,size):
            remaining={v for _,v,e in reports if not set(bad).intersection(e)}
            if len(remaining)>1:
                continue
            for v in remaining or {0,1}:
                best[v]=min(size,best[v])
                if size<=budget:
                    possible.add(v)
    return (*best,['conflict','no','yes','open'][sum(1<<i for i in possible)])

def fixtures():
    for title,rows,b,low,high,label in json.load(open('cases.json')):
        result=evaluate(rows,b)
        assert (low,high,label)==result==brute(rows,b)
        print(title,result,[explanation(rows,v) for v in (0,1)])
    tally=Counter()
    for seed in SEEDS:
        rng=random.Random(seed)
        for _ in range(100):
            reports=[(i,rng.randrange(2),rng.sample(range(6),rng.randint(1,3))) for i in range(6)]
            for b in range(3):
                before=evaluate(reports,b)
                assert before==brute(reports,b)
                tally[before[-1]]+=1
                for i,(_,v,e) in enumerate(reports):
                    assert before==evaluate(reports+[('copy',v,e)],b)
                    reduced=reports[:i]+reports[i+1:]
                    assert evaluate(reduced,b)==brute(reduced,b)
                    assert evaluate(reduced+[reports[i]],b)==before
    print('original states',dict(tally))

def judge(pred,y):
    return 'correct' if pred==y else 'wrong'

def experiment(seed):
    rng=random.Random(seed)
    rates=[.99]+[.75]*4
    def draw(y,ps):
        return [y if rng.random()<p else 1-y for p in ps]
    correct=[0]*5
    for _ in range(200):
        y=rng.randrange(2)
        for i,v in enumerate(draw(y,rates)):
            correct[i]+=v==y
    weights=[math.log((n+1)/(201-n)) for n in correct]
    counts=defaultdict(Counter)
    for regime in ['stable','drift','shared','hidden','one']:
        for _ in range(1000):
            if regime=='hidden':
                continue
            y=rng.randrange(2)
            if regime in ['stable','drift']:
                votes=draw(y,rates if regime=='stable' else [.10]+rates[1:])
            elif regime=='shared':
                votes=[1-y]*3+[y]*2
            else:
                bad=rng.randrange(6)
                votes=[y^(i==bad) for i in range(5)]
            for key in (['shared','hidden'] if regime=='shared' else [regime]):
                full=votes+[votes[0]]*4
                reports=[(j,v,[i]+(['common'] if key=='shared' and i<3 else []))
                         for j,(v,i) in enumerate(zip(full,[0,1,2,3,4,0,0,0,0]))]
                lo,hi,status=evaluate(reports)
                if key in ('shared','one'):
                    assert status==('yes' if y else 'no')
                for policy,pred in [('reports',sum(full)>=5),('origins',sum(votes)>=3),
                                    ('history',sum((2*v-1)*w for v,w in zip(votes,weights))>0)]:
                    counts[key,policy][judge(pred,y)]+=1
                counts[key,'bounded'][status if status in ('open','conflict') else judge(status=='yes',y)]+=1
    return correct,counts

def additions():
    # Exact copies, additional overlapping channels and distinct origins.
    base=[('A',1,['feed'])]
    for name,origins in [('copy',['feed']),('overlap',['feed','b']),('separate',['b'])]:
        for reply in [0,1]:
            if name=='copy' and reply==0:
                continue
            state=evaluate(base+[('B',reply,origins)])
            print(name,reply,state)
    # Does a third distinct check always settle a split, given the bound?
    for reply in [0,1]:
        split=[('A',1,['feed']),('B',0,['b']),('C',reply,['c'])]
        assert evaluate(split)[2]==('yes' if reply else 'no')
        print('third',reply,evaluate(split))

if __name__=='__main__':
    fixtures()
    additions()
    pooled=defaultdict(Counter)
    for seed in SEEDS:
        trained,counts=experiment(seed)
        print('seed',seed,'training hits',trained)
        for k,v in counts.items():
            pooled[k].update(v)
            print(seed,*k,dict(v))
    print('pooled regime method correct wrong open conflict')
    for k,v in pooled.items():
        print(*k,*(v[field] for field in ['correct','wrong','open','conflict']))
