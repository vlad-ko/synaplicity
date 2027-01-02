from route import Offer,eligible,choose,result,update
from dataclasses import replace
from collections import Counter
import json,random

def directory(rows):
    held,visible,grants=set(),set(),set()
    offers=[]
    for p,q,col,c,g,reason in rows:
        o=Offer(p,q,col,c,g,'other' if reason=='wrong-subject' else 'case',1 if reason=='stale' else 2)
        offers.append(o)
        if reason!='hidden':
            visible.add(p)
        if reason!='absent':
            held.add(o)
        key=(p,'other' if reason=='wrong-claim' else q,'case',2)
        if reason!='no-grant':
            grants.add(key)
        if reason=='revoked':
            grants.remove(key)
    return offers,held,visible,grants,'case',2

def price(plan):
    return None if plan is None else sum(x.cost for x in plan)

def works(target,plan,loss):
    for missing in [None]+(sorted({o.origin for o in plan}) if loss else []):
        found={}
        for i,t in enumerate(target):
            reply=tuple(o.readings[i] if o.origin!=missing else '?' for o in plan)
            if found.setdefault(reply,t)!=t:
                return False
    return True

def brute(target,offers,loss):
    lowest=None
    for bits in range(1<<len(offers)):
        selected=[o for k,o in enumerate(offers) if bits>>k&1]
        if works(target,selected,loss) and (lowest is None or price(selected)<lowest):
            lowest=price(selected)
    return lowest

def verify(target,rows):
    d=directory(rows)
    allowed=eligible(*d)
    reference=[o for o,r in zip(d[0],rows) if r[-1]=='ok']
    assert allowed==reference
    visible=[o for o in d[0] if o in d[1] and o.provider in d[2]]
    plain=choose(target,allowed)
    safe=choose(target,allowed,True)
    for loss,plan in enumerate([plain,safe]):
        assert price(plan)==brute(target,reference,loss)
        if plan is not None:
            assert works(target,plan,loss)
    # Change the hidden offers, then remove them completely.
    for variant in ([[p+' private',q+' private',col[::-1],c+1,g+' private',r] if r=='hidden'
                     else [p,q,col,c,g,r] for p,q,col,c,g,r in rows],
                    [row for row in rows if row[-1]!='hidden']):
        for loss in [False,True]:
            assert result(target,eligible(*directory(variant)),loss)==result(target,allowed,loss)
    shortcut=choose(target,visible)
    by_id=choose(target,[replace(o,origin=o.provider) for o in allowed],True)
    restored=[next(x for x in allowed if x.provider==o.provider) for o in by_id or []]
    return price(plain),price(safe),dict(
        ordinary=plain is not None,resilient=safe is not None,
        visibility_plan=shortcut is not None,unauthorized=any(o not in allowed for o in shortcut or []),
        provider_plan=by_id is not None,false_resilience=by_id is not None and not works(target,restored,True),
        hidden=any(r[-1]=='hidden' for r in rows))

cases=json.load(open('cases.json'))
for title,target,rows,c1,c2 in cases:
    x,y,stats=verify(target,rows)
    assert (x,y)==(c1,c2)
    allowed=eligible(*directory(rows))
    print(title,x,y,result(target,allowed))
    print('one loss:',[o.provider for o in choose(target,allowed,True) or []])

_,target,rows,*_=cases[0]
allowed=eligible(*directory(rows))
first=choose(target,allowed)[0]
for reply in ('0','1',None):
    t,remaining=update(target,allowed,first,reply)
    r=result(t,remaining)
    print('friends',reply,r)
    assert r['status']=={'0':'settled','1':'open',None:'no guaranteed plan'}[reply]
    if reply is None:
        assert t==target
# Authorized but inaccurate. Both said yes in row 3, false reply says otherwise.
t,remaining=update(target,allowed,first,'0')
assert result(t,remaining)['value']!=int(target[3])
print('expected failure: inaccurate authorized response misclassifies world 3')

freeze='fc0fcd288c082de440f25a96155125a800d17532'
total=Counter()
for seed in [int(freeze[i:i+8],16) for i in (0,8,16)]:
    rng=random.Random(seed)
    counts=Counter()
    for trial in range(100):
        def column():
            return ''.join(rng.choice('01') for _ in range(8))
        a,b=column(),column()
        while len(set(zip(a,b)))<4:
            a,b=column(),column()
        target=''.join(str(int(x!=y)) for x,y in zip(a,b))
        cols=[a,a,b,b]+[column() for _ in range(4)]
        rows=[[str(i),'q'+str(i),col,rng.randint(1,5),str(i//2 if trial%2 else i),
               rng.choice(['ok']*12+['hidden','absent','no-grant','revoked','wrong-claim','wrong-subject','stale'])]
              for i,col in enumerate(cols)]
        x,y,stats=verify(target,rows)
        counts.update(stats)
    print(seed,dict(counts))
    total.update(counts)
print('pooled',dict(total))
