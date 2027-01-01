"""Run with PR 70's research/challenge on PYTHONPATH."""
from itertools import product
import json
import random
import sys
from challenge import Challenger


def score(seed, n, value):
    rng = random.Random(seed)
    names = rng.sample(range(10000), n)
    probes = [f'p{i}' for i in names]
    screens = [f's{i}' for i in names]
    rules = {p: 'target' for p in probes}
    rules.update(dict(zip(screens, probes)))
    rules['audit'] = 'reference'
    evidence = {s: {'says': s+'@0' if value else ['not', s+'@0']}
                for s in screens + ['reference']}
    model = dict(steps=0, unknowns={'target':'bool', 'reference':'bool'},
                 rules=rules, evidence=evidence)
    engine = Challenger(model)
    result = engine.challenge('target', list(evidence), [(p,0) for p in probes])
    # Independent enumeration. In every opposite world the observed screens
    # stay fixed. Each intermediate probe can agree with either endpoint.
    expected = {}
    for bits in product([False, True], repeat=n):
        changes = frozenset(s if b else p for b,p,s in zip(bits,probes,screens))
        expected[changes] = {p+'@0' for b,p in zip(bits,probes) if b}
    assert result['established'] == ('must' if value else 'ruled out')
    assert result['complete']
    actual = {frozenset(h['touches']): set(h['tested_by']) for h in result['hypotheses']}
    assert actual == expected and all(not h['may_show'] for h in result['hypotheses'])
    # All n realities give the same observations. Only one probe differs in each.
    pick = result['next_check']['look']
    hits = sum(pick==p+'@0' for p in probes)
    # A shared disturbance also flips an independently anchored audit output.
    # The minimal explanations never require that extra failure.
    audit = engine.challenge('target', list(evidence), [('audit',0)])
    assert audit['established'] == result['established']
    assert not engine.challenge('target',list(evidence),[],widest=n-1)['hypotheses']
    return dict(seed=seed,n=n,value=value,sets=len(actual),pick=pick,hits=hits,
                audit_abstained=audit['nothing_to_look_at'],
                audit_observed=not value,audit_expected=value,
                predicted_candidates=probes)


if __name__ == '__main__':
    for seed in map(int,sys.argv[1:]):
        for n in range(2,6):
            for value in [True,False]:
                print(json.dumps(score(seed,n,value)),flush=True)
