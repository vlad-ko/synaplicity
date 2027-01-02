from gaps import table,oracle,greedy
from itertools import product
from time import perf_counter_ns
from collections import Counter
import statistics,random,json,operator

def replay(rows,r,current,cost):
    for n,i,j in r['gaps']:
        assert rows[i][0]!=rows[j][0] and rows[i][1][:n]==rows[j][1][:n]
    if r['status'] in ('extend','blind'):
        assert r['gaps'][0][0]==current
    if r['status']=='blind':
        assert r['gaps'][-1][0]==len(cost)
    if r['cost'] is not None:
        assert r['cost']==sum(cost[i] for i in r['checks'])
        for a,x in rows:
            for b,y in rows:
                assert a==b or any(x[i]!=y[i] for i in r['checks'])

def evaluate(expr,w):
    if isinstance(expr,str):
        return w[expr]
    if isinstance(expr,int):
        return expr
    op,*args=expr
    return {'and':operator.and_,'or':operator.or_,'not':operator.not_,
            'xor':operator.xor,'eq':operator.eq,'if':lambda a,b,c:b if a else c}[op](
                *(evaluate(x,w) for x in args))

for name,variables,condition,target,old,new,status,c in json.load(open('cases.json')):
    worlds=[dict(zip(variables,v)) for v in product([0,1],repeat=len(variables))]
    worlds=[w for w in worlds if evaluate(condition,w)]
    rows=[(evaluate(target,w),[evaluate(q,w) for _,_,q in old+new]) for w in worlds]
    cost=[p for _,p,_ in old+new]
    r=table(rows,cost,len(old))
    assert (status,c)==(r['status'],r['cost'])==oracle(rows,cost,len(old))
    replay(rows,r,len(old),cost)
    print(name,status,c,[(old+new)[i][0] for i in r['checks']])
    for n,i,j in r['gaps']:
        print('  identical on',n,worlds[i],worlds[j])

def generate(seed):
    rng=random.Random(seed)
    for trial in range(100):
        cost=[rng.randint(1,5) for _ in range(8)]
        rows=[]
        for i in range(16):
            v=[rng.randrange(2) for _ in range(8)]
            t=rng.randrange(2) if trial%3!=2 else v[0]^v[1]
            rows.append((t,v))
        if trial%3==1:
            rows[1]=(1-rows[0][0],rows[0][1][:])
        yield rows,cost

freeze='86fff441904c13a86b9b07b3f6ca4b95caf8528f'
stats=Counter()
a,b=[],[]
for seed in [int(freeze[i:i+8],16) for i in (0,8,16)]:
    for rows,cost in generate(seed):
        start=perf_counter_ns()
        r=table(rows,cost,5)
        t=perf_counter_ns()
        ref=oracle(rows,cost,5)
        end=perf_counter_ns()
        a.append((t-start)/1000)
        b.append((end-t)/1000)
        assert ref==(r['status'],r['cost'])
        replay(rows,r,5,cost)
        stats[ref[0]]+=1
        if ref[0] in ('current','extend'):
            g=greedy(rows,cost,5 if ref[0]=='current' else 8)
            assert g>=ref[1]
            stats['overpay']+=int(g>ref[1])
            stats['greedy cost']+=g
            stats['optimal cost']+=ref[1]
print(stats)
print('median us, implicit and explicit',statistics.median(a),statistics.median(b))
# Deliberately incomplete source model versus one allowing a copied signal.
for sources in ([0],[0,1]):
    rows=[(not shared,[a,b]) for a,b,shared in product([0,1],[0,1],sources) if not shared or a==b]
    print('allowed shared-source states',sources,table(rows,[1,1],2))
