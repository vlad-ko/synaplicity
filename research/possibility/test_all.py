"""Incident plus random cases: both engines and two separate checkers. Nothing is filtered out."""
import random,sys,logging; logging.disable(logging.WARNING)
from case import load,V; from brute import Brute; from engine import Engine; from satengine import Sat; import oracle
def rand(rg,n):
    U=['x%d'%i for i in range(n)]; log=[]; ev=[];con=[]; br={'main':None}
    def form(d=2):
        if d==2 and rg.random()<.6: return ['or']+[u if rg.random()<.5 else ['not',u] for u in rg.sample(U,rg.randint(2,3))]
        if d==0 or rg.random()<.3: u=rg.choice(U); return u if rg.random()<.6 else ['not',u]
        op=rg.choice(['and','or','or','implies','iff','xor','one']); k=2 if op in('implies','iff') else rg.choice([2,3]); return [op]+[form(d-1) for _ in range(k)]
    t=0
    for i in range(rg.randint(8,15)):
        t=max(0,t+rg.randint(-1,2)); b=rg.choice(list(br)); r=dict(id='r%d'%i,known=t,branch=b); k=rg.random()
        if k<.5 or i<3: r.update(kind='evidence',says=form()); ev.append(r['id'])
        elif k<.8:
            w=[rg.choice([rg.choice(U),'!'+rg.choice(U),'@'+rg.choice(ev)]+['='+rg.choice('ABCD')]) for _ in range(rg.randint(1,3))]
            c=rg.choice('ABCD'); # no filter: late support and cycles are both allowed

            r.update(kind='rule',when=w); r['for']=c; con.append(c)
        else: r.update(kind='withdraw',target=rg.choice(log)['id'])
        log.append(r)
        if i==5: br['alt']=['main',i+1]
    if not con: log.append(dict(id='z',known=t,branch='main',kind='rule',when=[U[0]],**{'for':'A'}))
    return load(dict(unknowns=U,branches=br,log=log))
def same(c,views,exh,stats):
    B=Brute(c); E=[Engine(c,'view'),Engine(c,'once')]; S=Sat(c); outc=[c['unknowns'][0],['not',c['unknowns'][0]]]
    for i,v in enumerate(views):
        o=views[(i+1)%len(views)]
        for k in c['conclusions']:
            b=B.verdict(v,k); stats[b['verdict']]=stats.get(b['verdict'],0)+1
            if exh: assert oracle.verdict(c,v,k)==b,(v,k,b,oracle.verdict(c,v,k))
            assert S.verdict(v,k)==b['verdict'],(v,k); bb=B.breakers(v,k); sb=S.breakers(v,k)
            assert (sb is None)==(bb is None) and (bb is None or (sb[0],sb[1])==(bb[0],bb[1])),(v,k,bb,sb)
            if bb:
                stats['breaker checks']=stats.get('breaker checks',0)+1
                hit=lambda F,G:all(any(x&y for _ in[0]) for x in F for y in G)
                assert all(x&y for x in bb[0] for y in bb[1])
            for e in E:
                assert e.verdict(v,k)==b,(v,k,b,e.verdict(v,k)); assert e.breakers(v,k)==bb,(v,k)
                cs=e.conditions(v,k); assert B.check_conditions(v,k,cs)
                if exh: assert cs==B.conditions(v,k)
                if v['suppose']==o['suppose']: assert e.disagreement(v,o,k)==B.disagreement(v,o,k)
        for e in E:
            assert e.change(v,o)==B.change(v,o); assert e.partition(v,outc)==B.partition(v,outc)
            ov=c['unknowns'][1:4]; assert e.partition(v,outc,ov)==B.partition(v,outc,ov)
    for e in E: assert e.across(views)==B.across(views)
    return B,E
if __name__=='__main__':
  if sys.argv[1]=='incident':
    c=load('incident.json'); vs=[V(known=96),V(known=3),V(known=72),V(known=80),V(revision=20),V('agent-a'),V('agent-b'),V(aside=['ci-record']),V(known=80,suppose=['not','flag_change'])]
    st={}; B,E=same(c,vs,False,st)
    for e in E:
        for v in (V(),V('agent-a'),V('agent-b')): assert e.expiry(v,'rollback')==B.expiry(v,'rollback')
    print('incident: all ten questions agree on',len(vs),'views',st)
  else:
    st={}; N=int(sys.argv[1]); done=0; rg=random.Random(1)
    while done<N:
        c=rand(rg,rg.randint(4,6))
        L=len(c['log']); br=list(c['branches'])
        views=[V(rg.choice(br),rg.choice([None,rg.randint(1,L)]),rg.choice([None,rg.randint(0,8)]),rg.sample([r['id'] for r in c['log']],rg.randint(0,2)),rg.choice([True,c['unknowns'][0]])) for _ in range(4)]
        same(c,views,True,st); done+=1
    print('random cases:',done,st)
