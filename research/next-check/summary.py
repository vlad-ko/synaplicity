import json,statistics
rows=[r for r in map(json.loads,open('results.jsonl')) if r['trial']=='mix']
assert len(rows)==300
for k in ['total','greedy','adaptive','fixed']:
 print(k,sum(r[k] for r in rows))
print('adaptive beats fixed',sum(r['adaptive']>r['fixed'] for r in rows))
print('median ms, greedy adaptive fixed',*[statistics.median(r['ms'][i] for r in rows) for i in range(3)])
