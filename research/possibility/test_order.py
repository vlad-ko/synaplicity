"""Order must not matter: regression tests for the version 0.1 defect, and the same check on random cases."""
import random,sys,logging; logging.disable(30)
from case import load,V; from brute import Brute; from engine import Engine; from satengine import Sat; import oracle
from test_all import rand
E=lambda i,s,k=1:dict(id=i,kind='evidence',known=k,says=s)
R=lambda i,f,*w,k=1:dict(id=i,kind='rule',known=k,when=list(w),**{'for':f})
X=lambda i,t,k=1:dict(id=i,kind='withdraw',known=k,target=t)
def all4(log,U,c,**v):
    case=load(dict(unknowns=U,log=[dict(r) for r in log])); v=V(**v)
    r={Brute(case).verdict(v,c)['verdict'],oracle.verdict(case,v,c)['verdict'],Engine(case).verdict(v,c)['verdict'],Engine(case,'once').verdict(v,c)['verdict'],Sat(case).verdict(v,c)}
    assert len(r)==1,r; return r.pop()
U=['probe','tickets','z']; base=[E('no-probe',['not','probe']),E('has-tickets','tickets')]
page=R('page','page','=down'); wake=R('wake','wake','=page'); probe=R('by-probe','down','probe'); late=R('by-tickets','down','tickets',k=3)
def late_support(): 
    log=base+[probe,page,late]; assert all4(log,U,'page')=='necessary' and all4(log,U,'page',known=2)=='unsupported'
def propagation(): assert all4(base+[wake,page,probe,late],U,'wake')=='necessary'
def withdraw_and_restore():
    log=base+[page,probe,late,X('gone','by-tickets',5),X('back','gone',7)]
    assert [all4(log,U,'page',known=k) for k in(1,3,5,7)]==['unsupported','necessary','unsupported','necessary']
def cycle_is_not_support():
    loop=[R('a','A','=B'),R('b','B','=A')]; assert all4(base+loop,U,'A')=='unsupported'
    assert all4(base+loop+[R('a2','A','tickets')],U,'B')=='necessary'; assert all4(base+loop+[R('a2','A','tickets'),X('x','has-tickets')],U,'B')=='possible'
def shuffled(n):
    g=random.Random(11); moved=0
    for _ in range(n):
        c=rand(g,g.randint(4,6)); log=[{k:x for k,x in r.items() if k not in('revision','branch')} for r in c['log']]; L=log[:]; g.shuffle(L); out=[]; ids=set()
        while L: # a withdrawal still has to follow its target
            for r in L:
                if r['kind']!='withdraw' or r['target'] in ids: out.append(r); ids.add(r['id']); L.remove(r); break
        a,b=(load(dict(unknowns=c['unknowns'],log=[dict(r) for r in x])) for x in(log,out)); moved+=[r['id'] for r in log]!=[r['id'] for r in out]
        for k in(None,3):
            v=V(known=k)
            for q in a['conclusions']:
                for K in(lambda c:Brute(c),lambda c:Engine(c),lambda c:Engine(c,'once')):
                    x,y=K(a),K(b); assert x.verdict(v,q)==y.verdict(v,q); 
                x,y=Engine(a),Engine(b); assert x.breakers(v,q)==y.breakers(v,q) and x.conditions(v,q)==y.conditions(v,q); assert Sat(a).verdict(v,q)==Sat(b).verdict(v,q)
    return moved
if __name__=='__main__':
    for f in(late_support,propagation,withdraw_and_restore,cycle_is_not_support): f(); print('ok',f.__name__)
    n=int(sys.argv[1]) if len(sys.argv)>1 else 500; print('ok',shuffled(n),'reordered random cases give identical answers')
