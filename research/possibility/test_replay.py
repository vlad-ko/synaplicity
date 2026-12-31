"""Decision-time regressions. A decision may rest only on what was recorded before it."""
import logging; logging.disable(30)
from case import load,V,at_decision; from brute import Brute; from engine import Engine; from satengine import Sat; from postmortems import ALL,build
import oracle
EXPECTED={('aws','restart-lease-managers'):'possible',('aws','disable-failover'):'necessary',('cloudflare','repair-kv'):'possible',('cloudflare','bypass'):'possible',('cloudflare','roll-back-file'):'possible',('hawaii','public-explanation'):'possible'}
by_time=lambda c,d:V(d['branch'],known=d['known'])          # the original, wrong logic
def decisions():
    for n in ALL:
        c=build(n)
        for d in c['log']:
            if d['kind']=='decision': yield n,c,d
def expected(view): return {(n,d['id']):Sat(c).verdict(view(c,d),d['basis']) for n,c,d in decisions()}
def checkers():
    """The small cases against the exhaustive checkers too. AWS has too many unknowns to enumerate."""
    for n,c,d in decisions():
        if n=='aws': continue
        v=at_decision(c,d); b=Brute(c).verdict(v,d['basis']); assert b==Engine(c).verdict(v,d['basis']) and b['verdict']==EXPECTED[n,d['id']]
        if n=='hawaii': assert oracle.verdict(c,v,d['basis'])==b
def later_disclosures_cannot_leak(view):
    """Append a record at the decision's own timestamp that would settle the question. The earlier answer must not move."""
    for n,c,d in decisions():
        extra=[dict(id=f'late-{i}',kind='evidence',known=d['known'],branch=d['branch'],says=u if not neg else ['not',u]) for i,(u,neg) in enumerate((x.lstrip('!'),x[0]!='!') for r in c['log'] if r['kind']=='rule' and r['for']==d['basis'] for x in r['when'])]
        log=[{k:x for k,x in r.items() if k!='revision'} for r in c['log']]; more=load(dict(c,log=log+extra)); e=next(r for r in more['log'] if r['id']==d['id'])
        if Sat(more).verdict(view(more,e),d['basis'])!=Sat(c).verdict(view(c,d),d['basis']): return n,d['id']
def hawaii_rests_on_an_assumption():
    B=Brute(build('hawaii')); f=lambda t,*a:tuple(B.verdict(V(b,known=t,aside=a),'wrong-button')['verdict'] for b in('public','investigators'))
    for t in(100,2880): assert f(t)==f(t,'i-statement')==('necessary','possible') and f(t,'trust-official')==('possible','possible')
if __name__=='__main__':
    assert expected(at_decision)==EXPECTED; print('ok six decisions, each pinned to its own revision')
    checkers(); print('ok exhaustive checkers agree on the Cloudflare and Hawaii decisions')
    assert later_disclosures_cannot_leak(at_decision) is None; print('ok a later record at the same minute changes nothing')
    wrong=expected(by_time); changed=sorted(k for k in EXPECTED if wrong[k]!=EXPECTED[k]); assert ('cloudflare','bypass') in changed and later_disclosures_cannot_leak(by_time); print('ok the original logic fails both tests, on',changed)
    hawaii_rests_on_an_assumption(); print('ok the Hawaii difference depends on the assumed public trust, not on the officer’s statement')
