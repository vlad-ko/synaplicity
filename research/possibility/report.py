import json,statistics as st
R=[json.loads(l) for l in open('results/scaling.jsonl')]; m=lambda x:st.median(x)
def s(x): return '-' if x is None else f'{x:.1f}' if x<100 else f'{x:,.0f}'
for f in dict.fromkeys(r['family'] for r in R):
    print('\n'+f)
    for n in sorted({r['n'] for r in R if r['family']==f}):
        for e in('view','view-fixed','once','once-fixed','sat','ganak'):
            q=[r for r in R if (r['family'],r['n'],r['engine'])==(f,n,e)]
            if not q: continue
            g=lambda k:(lambda v:m(v) if len(v)==len(q) else None)([r[k] for r in q if r.get(k) is not None])
            print(f"{n:5} {e:11} finished {sum(r.get('done',False) for r in q)}/{len(q)} first {s(g('first_ms')):>9} split10 {s(g('split10_ms')):>9} correction {s(g('correction_ms')):>8} nodes {s(g('nodes')):>9} once {s(g('nodes_once')):>9}")
# engines that finished the same case must agree on 30 corrected verdicts
bad=0;tot=0
for k in {(r['family'],r['n'],r['seed']) for r in R}:
    v={r['verdicts'] for r in R if (r['family'],r['n'],r['seed'])==k and r.get('verdicts')}; tot+=bool(v); bad+=len(v)>1
print('\ncases with a finisher',tot,'disagreements between engines',bad)
