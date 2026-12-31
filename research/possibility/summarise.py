import json,statistics as st
R=[json.loads(l) for l in open('results/measure.jsonl')]; f=lambda x:'-' if x is None else f'{x:,.1f}' if isinstance(x,float) and x<100 else f'{x:,.0f}'
print('width bound:',{r['args'][0]:(r['width']) for r in R if r['fn']=='width'})
def comp(spec,h): return [r for r in R if r['fn']=='compile' and r['args'][1]==h and r['args'][0]==spec]
H=('manual','dynamic','learned-1','learned-2','random')
print('\nREAL CASES nodes (min/median/max), compile ms, plan ms')
for s in('aws@157','aws@342','aws@436','cloudflare@125','cloudflare@157','hawaii@24480'):
    for h in H:
        q=[r for r in comp(s,h) if 'nodes' in r]; n=[r['nodes'] for r in q]; print(s,h,min(n),st.median(n),max(n),'| compile',f(st.median([r['compile_ms'] for r in q])),'plan',f(st.median([r['plan_ms'] for r in q])),'split',f(st.median([r['split_ms'] for r in q])),'runs',len(n))
    for r in R:
        if r['fn']=='corrections' and r['args'][0]==s: print('  corrections',r['args'][1],r.get('end') or (f(r['first_ms']),f(r['correction_ms']),f(r['worst_ms']),r['nodes']))
        if r['fn']=='why' and r['args'][0]==s: print('  why',r.get('end') or r['why'])
print('\nPORTFOLIOS two seeds: nodes / compile ms / plan ms')
for l in(0,2,6):
    for k in(1,2,4,8,16,32):
        for h in H:
            q=[r for d in(0,1) for r in comp(f'{k}-{l}-{d}',h)]
            if q: print(f'links {l} copies {k:2} unknowns {71*k:4} {h:10}',[r.get('end') or (r['nodes'],f(r['compile_ms']),f(r['plan_ms'])) for r in q])
print('\nOTEL')
for n in(120,240,480):
    for h in('learned-1','learned-2','dynamic'): print(n,h,[r.get('end') or (r['nodes'],f(r['compile_ms']),f(r['plan_ms'])) for r in comp(f'otel{n}',h)])
print('\nSTREAM / CORRECTIONS / PARTIAL')
for r in R:
    if r['fn'] in('stream','partial') or (r['fn']=='corrections' and r['args'][0].split('@')[0] not in('aws','cloudflare','hawaii')): print({k:v for k,v in r.items()})
