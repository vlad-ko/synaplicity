"""Run from this directory with Python 3 after all three Node runs."""
from pathlib import Path
from statistics import median
import json

rows = []
for seed in [2711227453, 2167718945, 3470276515]:
    runs = [json.loads(line) for line in Path(f'{seed}.jsonl').read_text().splitlines()]
    assert len(runs) == len({(r['name'],r['n'],r['source'],r['round'],r['method']) for r in runs}) == 108
    rows.extend(runs)
print('Reads including repeats', sum(r['questions'] for r in rows))
for name in ['checkout','dialogue']:
    for n in [8,128,1024]:
        for method in ['direct','relational','synaplicity']:
            group = [r for r in rows if (r['name'],r['n'],r['method'])==(name,n,method)]
            assert len(group)==18
            print(name,n,method, *[round(median(r[key] for r in group),2) for key in ['load','build','read','total']])
for part in Path('methods.mjs').read_text().split('export function ')[1:]:
    print(part.split('(')[0],sum(bool(line.strip()) for line in part.splitlines()))
extra = [json.loads(line) for line in Path('reuse.jsonl').read_text().splitlines()]
assert len(extra)==48
for name in ['checkout','dialogue']:
    for n in [8,128,1024]:
        print(name,n,*[round(median(r['total'] for r in extra if
              (r['method'],r['name'],r['n'])==(m,name,n)),2) for m in ['synaplicity','prepared']])
