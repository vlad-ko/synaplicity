"""R10. Run from this directory with z3-solver installed. No network or repository changes."""
import itertools, json, random, statistics, time, platform
from collections import Counter
import z3

FREEZE='e4b501a3f9128074ddeed324e40b79545c8133f1'
SEEDS=[int(FREEZE[i:i+8],16) for i in (0,8,16)]
INF=float('inf')

def graph(rows,q):
    x,y,lo,hi=q
    edges=[e for a,b,l,h in rows for e in ((b,a,h),(a,b,-l))]
    vertices={x,y}|{v for a,b,l,h in rows for v in (a,b)}
    def distance(start,end):
        d={v:0 if start is None or v==start else INF for v in vertices}
        for _ in vertices:
            changed=False
            for a,b,c in edges:
                if d[a]+c<d[b]:
                    d[b]=d[a]+c
                    changed=True
            if not changed:
                return d[end]
        return None
    if distance(None,x) is None:
        return 'conflict'
    low,high=-distance(x,y),distance(y,x)
    if low>=lo and high<=hi:
        return 'yes'
    if high<lo or low>hi:
        return 'no'
    return 'open'

def smt(rows,q):
    s=z3.Solver()
    def condition(a,b,l,h):
        diff=z3.Int(a)-z3.Int(b)
        return z3.And(diff>=l,diff<=h)
    s.add([condition(*r) for r in rows])
    inside=condition(*q)
    ans=[s.check(test) for test in (inside,z3.Not(inside))]
    assert z3.unknown not in ans
    return {(True,True):'open',(True,False):'yes',(False,True):'no',
            (False,False):'conflict'}[tuple(t==z3.sat for t in ans)]

def exhaustive(rows,q):
    outcomes=set()
    for vals in itertools.product(range(5),repeat=3):
        v=dict(zip('abc',vals),zero=0)
        def fits(r):
            a,b,l,h=r
            return l<=v[a]-v[b]<=h
        if all(map(fits,rows)):
            outcomes.add(fits(q))
    if len(outcomes)==2:
        return 'open'
    if not outcomes:
        return 'conflict'
    return 'yes' if True in outcomes else 'no'

def combine(values):
    options=set(values)
    if len(options)==1:
        return next(iter(options))
    return 'dispute' if 'conflict' in options else 'open'

def trial(rows,maps,q,small=False):
    before=json.dumps(rows)
    answers={}
    for key,extra in maps.items():
        branch=rows+extra
        a=graph(branch,q)
        assert a==smt(branch,q),(branch,q,a)
        if small:
            assert a==exhaustive(branch,q)
        answers[key]=a
    detached=graph(rows,q)
    assert detached==smt(rows,q)
    if small:
        assert detached==exhaustive(rows,q)
    assert json.dumps(rows)==before
    assert all(graph(rows+maps[k],q)==a for k,a in answers.items())
    return answers,combine(answers.values()),detached

def hand():
    for name,rows,maps,q,expected,off in json.load(open('cases.json')):
        a,status,detached=trial(rows,maps,q)
        assert list(a.values())==expected and detached==off
        print(name,a,status,'detached',off)
        if set(maps)=={'ahead','behind'}:
            hull=graph(rows+[['event','b',-1,1]],q)
            assert hull=='open' and status=='no'
            print('merged range',hull)

def synthetic(seed):
    rng=random.Random(seed)
    counts=Counter()
    bounds=[(v,'zero',0,4) for v in 'abc']
    def interval():
        a,b=rng.sample('abc',2)
        l,h=sorted([rng.randint(-4,4),rng.randint(-4,4)])
        return a,b,l,h
    for i in range(100):
        rows=bounds+[interval() for _ in range(rng.randrange(4))]
        q=interval()
        maps={n:[('a','b',n,n)] for n in (-1,0,1)}
        a,status,off=trial(rows,maps,q,True)
        counts[status]+=1
        if a[0] in ('yes','no') and status!=a[0]:
            counts['zero_unqualified']+=1
            if ('no' if a[0]=='yes' else 'yes') in a.values():
                counts['zero_opposed']+=1
            if off in ('yes','no'):
                counts['detached_already_decisive']+=1
        if graph(rows+[('a','b',-1,1)],q)!=status:
            counts['hull_changed_status']+=1
    print(seed,dict(counts))
    return counts

def timing(fn,expected):
    times=[]
    for i in range(4):
        start=time.perf_counter_ns()
        value=fn()
        elapsed=time.perf_counter_ns()-start
        assert value==expected
        if i:
            times.append(elapsed)
    return statistics.median(times)/1000

def interval_equal(a,b):
    if a[1]<b[0] or b[1]<a[0]:
        return 'no'
    return 'yes' if a[0]==a[1]==b[0]==b[1] else 'open'

def bench():
    print('median microseconds incl solver setup, excluding input generation')
    for n in (2,31,365,10**9):
        rows=[('a','zero',1,n),('b','zero',1,n)]
        q=('a','b',0,0)
        print(n,'dates, direct / graph / Z3',timing(lambda:interval_equal((1,n),(1,n)),'open'),
              timing(lambda:graph(rows,q),'open'),timing(lambda:smt(rows,q),'open'))
    for n in (10,100,1000):
        for reverse in (False,True):
            rows=[(str(i+1),str(i),1,2) for i in range(n)]
            if reverse:
                rows.reverse()
            q=(str(n),'0',n,2*n)
            print(n,'steps, reversed',reverse,'graph / Z3',timing(lambda:graph(rows,q),'yes'),
                  timing(lambda:smt(rows,q),'yes'))

if __name__=='__main__':
    print(platform.python_version(),z3.get_version_string(),FREEZE)
    hand()
    print('pooled',dict(sum((synthetic(s) for s in SEEDS),Counter())))
    bench()
