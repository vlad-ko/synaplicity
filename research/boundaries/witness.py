"""Post-run check of P3 by replaying every Boolean assignment, including extra slips."""
from itertools import product
from pathlib import Path
import json

total = 0
for record in map(json.loads, Path('paired.jsonl').read_text().splitlines()):
    n, value = record['n'], record['value']
    # Screens and reference are fixed by evidence. Enumerate all other values.
    worlds = []
    for target, audit, *probes in product([False,True], repeat=n+2):
        if target == value:
            continue
        changes = {('probe',i) for i,p in enumerate(probes) if p!=target}
        changes.update(('screen',i) for i,p in enumerate(probes) if p!=value)
        if audit != value:
            changes.add(('audit',0))
        worlds.append((changes,audit))
    minimal = [(s,a) for s,a in worlds if not any(t<s for t,_ in worlds)]
    assert len(minimal)==record['sets'] and all(a==value for _,a in minimal)
    assert any(a!=value and len(s)==n+1 for s,a in worlds)
    assert record['audit_abstained']
    total+=1
print('Groups with an observable nonminimal alternative:',total)
