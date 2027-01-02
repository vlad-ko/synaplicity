"""Finite research prototype. All internal rows and policies are synthetic."""
from itertools import combinations
from dataclasses import dataclass

@dataclass(frozen=True)
class Offer:
    provider: str
    claim: str
    readings: str
    cost: int
    origin: str
    subject: str
    revision: int

def eligible(offers,held,visible,grants,subject,revision):
    return [o for o in offers if o.provider in visible and o in held
            and (o.subject,o.revision)==(subject,revision)
            and (o.provider,o.claim,subject,revision) in grants]

def choose(target,offers,outage=False):
    """Each opposite pair must differ on one or two independently failing origins."""
    assert target and all(o.cost>0 and len(o.readings)==len(target) for o in offers)
    pairs=[(i,j) for i,j in combinations(range(len(target)),2) if target[i]!=target[j]]
    if not pairs:
        return []
    needs=[{k for k,o in enumerate(offers) if o.readings[i]!=o.readings[j]} for i,j in pairs]
    limit=1+int(outage)
    best=None
    seen=set()
    def visit(taken,price):
        nonlocal best
        if taken in seen or (best and price>=best[0]):
            return
        seen.add(taken)
        branch=None
        for edge in needs:
            used={offers[k].origin for k in edge & taken}
            if len(used)>=limit:
                continue
            choices={k for k in edge if offers[k].origin not in used}
            if len({offers[k].origin for k in choices})+len(used)<limit:
                return
            if branch is None or len(choices)<len(branch):
                branch=choices
        if branch is None:
            best=price,sorted(taken)
            return
        for k in sorted(branch,key=lambda k:(offers[k].cost,k)):
            visit(taken|{k},price+offers[k].cost)
    visit(frozenset(),0)
    if best is None:
        return None
    def rank(k):
        o=offers[k]
        worst=max(sum(o.readings[i]==o.readings[j]==v for i,j in pairs) for v in '01')
        return worst,o.cost,k
    return [offers[k] for k in sorted(best[1],key=rank)]

def result(target,offers,outage=False):
    selected=choose(target,offers,outage)
    if selected is None:
        return {'status':'no guaranteed plan'}
    if not selected:
        return {'status':'settled','value':int(target[0])}
    o=selected[0]
    return {'status':'open','ask':o.provider,'question':o.claim,'subject':o.subject,
            'revision':o.revision,'fixedCost':sum(x.cost for x in selected),
            'toleratedOriginLosses':int(outage)}

def update(target,offers,question,reply):
    """A valid reading filters situations. Silence removes options, never worlds."""
    from dataclasses import replace
    if reply is None:
        return target,[o for o in offers if o.origin!=question.origin]
    keep=[i for i,v in enumerate(question.readings) if v==reply]
    if not keep:
        raise ValueError('inconsistent response')
    narrow=lambda s: ''.join(s[i] for i in keep)
    return narrow(target),[replace(o,readings=narrow(o.readings)) for o in offers if o!=question]
