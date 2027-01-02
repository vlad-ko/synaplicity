"""Exploratory, after the results: why did a second reason make things worse? python3 why.py"""
import check
from net import *
def part(**k): W=world(**k); return round(len(open_(W,()))/W['N'],3)
if __name__=='__main__':
    z=27010300; A=lambda **k:round(S.mean(part(seed=z+i,**k) for i in range(3)),3); O={}
    for d in(.7,1.2,2):
        for k in(1,2): O[f'{d} links, {k} reason(s)']=dict(usual=A(rest=d,reasons=k),no_objections=A(rest=d,reasons=k,object_=0),no_circles=A(rest=d,reasons=k,order=True),neither=A(rest=d,reasons=k,order=True,object_=0),no_exceptions=A(rest=d,reasons=k,need=1))
        print(json.dumps(O),flush=True); O={}
    # small worlds, against the definition itself
    for k in(1,2):
        c=collections.Counter()
        for i in range(400):
            W=world(z+1000+i,n=6,rest=1.2,reasons=k,object_=.5,fire=.5); w=look(W,()); R=[((h if h!=CLASH else CLASH),frozenset(a),frozenset(u),f'r{j}') for j,((h,),a,u) in enumerate(W['R'])]
            for x in range(W['N']):
                e=check.follows(R,x); m=w.says(x); c['questions']+=1; c['exactly settled']+=len(e)==1 and 'either' not in e; c['one pass settles']+=m is not None; c['wrong']+=m is not None and e!={m}
        print(k,'reason(s), 12 statements',json.dumps(c),flush=True)
