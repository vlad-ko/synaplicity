"""Exploratory reanalysis of the first run. No new holdout."""
from run import graph, exhaustive, SEEDS, random, Counter, json, combine

def payload(rows,maps,q,fn=graph):
    independent=fn(rows,q)
    branches={k:fn(rows+v,q) for k,v in maps.items()}
    rejected=[k for k,v in branches.items() if v=='conflict']
    if independent=='conflict':
        issue='reports-conflict'
    elif len(rejected)==len(maps):
        issue='no-compatible-map'
    elif rejected:
        issue='some-incompatible'
    else:
        issue='none'
    if independent in ('yes','no'):
        answer,basis=independent,'reports'
    elif issue=='none' and combine(branches.values()) in ('yes','no'):
        answer,basis=combine(branches.values()),'listed-maps'
    else:
        answer,basis=None,None
    return dict(answer=answer,basis=basis,issue=issue,incompatible=rejected,detached=independent,branches=branches)

def sample(seed):
    rng=random.Random(seed)
    bounds=[(v,'zero',0,4) for v in 'abc']
    def interval():
        a,b=rng.sample('abc',2)
        l,h=sorted([rng.randint(-4,4),rng.randint(-4,4)])
        return a,b,l,h
    for i in range(100):
        rows=bounds+[interval() for _ in range(rng.randrange(4))]
        q=interval()
        yield rows,{n:[('a','b',n,n)] for n in (-1,0,1)},q

if __name__=='__main__':
    stats=Counter()
    for seed in SEEDS:
        for args in sample(seed):
            p=payload(*args)
            assert p==payload(*args,fn=exhaustive)
            initial=combine(p['branches'].values())
            stats[initial,p['issue'],p['basis']]+=1
            if p['basis']=='reports':
                assert all(x in (p['answer'],'conflict') for x in p['branches'].values())
            if p['basis']=='listed-maps':
                assert set(p['branches'].values())=={p['answer']}
    for key,value in stats.items():
        print(key,value)
    for title,rows,maps,q,*_ in json.load(open('cases.json')):
        print(title,json.dumps(payload(rows,maps,q)))
