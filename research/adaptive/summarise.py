"""Print the tables behind FINDINGS.md from the raw results."""
import json
rows=lambda f:[json.loads(l) for l in open(f'results/{f}.jsonl')]
print('RESTART, all strategies, machine shared with another benchmark. Seconds: total | adapting | answers identical'); T={}
for r in rows('restart_loaded'): T.setdefault(r['workload'],{}).setdefault(r['how'],[]).append(r)
for w,d in T.items():
    ref=[x.get('answers') for x in d['fixed']]
    for h,v in d.items():
        done=[x for x in v if 'end' not in x]; tot=sum(x['read_ms']+x['adapt_ms']+x['answer_ms']+x['save_ms'] for x in done)/1e3
        print(w,f'{h:9}',f'{len(done)}/12 sessions',f'{tot:7.1f}',f"{sum(x['adapt_ms'] for x in done)/1e3:6.1f}",'session 1/7/12:',[round((x['adapt_ms']+x['answer_ms'])/1e3,2) for x in done if x['session'] in(1,7,12)],'last nodes',done[-1]['nodes'][-1] if done else None,'revised',sum(x['revised'] for x in done),'same' if [x['answers'] for x in done]==ref[:len(done)] else 'DIFFERENT','save',round(sum(x['save_ms'] for x in done)/len(done),1) if done else None)
print('\nRESTART, three repeats alone on the machine. Seconds per run'); runs={}
for r in rows('restart'):
    k=(r['workload'],r['how']); runs.setdefault(k,[])
    if r['session']==1: runs[k].append([])
    runs[k][-1].append(r)
for k,v in runs.items(): print(*k,[round(sum(x['read_ms']+x['adapt_ms']+x['answer_ms']+x['save_ms'] for x in s)/1e3,2) for s in v])
print('\nEXPLAIN')
for r in rows('explain'): print({k:v for k,v in r.items() if k not in('first','example')})
print('\nHISTORY')
for r in rows('history'): print({k:v for k,v in r.items()})

for name in('inplace','pins','engine','durable'):
    print('\n'+name.upper())
    for r in rows(name): print({k:v for k,v in r.items() if k not in('answers','prefix')})
