"""Apply the frozen decision in PLAN.md to a results file."""
import sys,json,math,statistics as st
rows=[json.loads(l) for l in open(sys.argv[1] if len(sys.argv)>1 else 'results/held.jsonl')]; H=tuple(dict.fromkeys(r['how'] for r in rows))
R={}; O={}
for r in rows: (O if r.get('reopened') else R).setdefault((r['stream'],r['mix']),{}).setdefault(r['how'],[]).append(r)
med=lambda k,h,f='total_s':st.median(30 if 'end' in x and f=='total_s' else x.get(f,0) for x in R[k][h])
gm=lambda l:math.exp(sum(map(math.log,l))/len(l))
print(len(R),'streams.',sum(len(v) for r in R.values() for v in r.values()),'runs. Failures:',{h:sum('end' in x for r in R.values() for x in r[h]) for h in H},'\n')
print('method     total s  geo-mean ms  median p50 us  median p99 us  worst event ms  most memory MB')
for h in H: print(f"{h:9}{sum(med(k,h) for k in R):9.1f}{gm([med(k,h)*1e3 for k in R]):13.0f}{st.median(med(k,h,'p50_us') for k in R):15.1f}{st.median(med(k,h,'p99_us') for k in R):15.0f}{max(x['max_ms'] for r in R.values() for x in r[h] if 'max_ms' in x):16.0f}{max(x['peak_mb'] for r in R.values() for x in r[h] if 'peak_mb' in x):17}")
def test(new,old):
    tot=sum(med(k,new) for k in R)/sum(med(k,old) for k in R); g=gm([med(k,new)/med(k,old) for k in R]); tail=sum(med(k,new,'p99_us')<=1.5*med(k,old,'p99_us') for k in R)/len(R); wins=sum(med(k,new)<med(k,old) for k in R)
    ok=tot<=.9 and g<1 and tail>=.9; print(f"\n{new} against {old}: total {tot:.2f}x, per-stream {g:.2f}x, tail acceptable on {tail:.0%}, faster on {wins} of {len(R)}. {'ADOPT' if ok else 'KEEP '+old.upper()}")
test('careful','solver')
if 'brisk' in H: test('brisk','solver'); test('brisk','careful')
if 'selector' in H:
    test('selector','careful'); test('selector','solver'); test('summary','careful')
    best=sum(min(med(k,h) for h in('careful','summary')) for k in R); print(f"\nPerfect choice in hindsight between careful and summary: {best/sum(med(k,'careful') for k in R):.3f}x careful. Summary faster on:",[k for k in R if med(k,'summary')<med(k,'careful')])
    free=[k for k in R if med(k,'summary')-med(k,'summary','change_s')<med(k,'careful')]; print('If updating a summary cost nothing it would win on',len(free),'streams:',free)
    s=[r for x in R.values() for r in x['selector']]; print('Selector built a summary on',sum(any(r['builds'] for r in x['selector']) for x in R.values()),'streams and went back on',sum(any(r['went_back'] for r in x['selector']) for x in R.values()),'. Time spent deciding and building:',round(sum(med(k,'selector','deciding_s') for k in R),2),'s')
print('\nby mix, total s'); 
for m in sorted({k[1] for k in R}): print(f"{m:10}",{h:round(sum(med(k,h) for k in R if k[1]==m),2) for h in H},'searches per question',{h:round(sum(med(k,h,'searches') for k in R if k[1]==m)/sum(med(k,h,'answers') for k in R if k[1]==m),2) for h in H})
print('\nby case, total s')
for c in dict.fromkeys(k[0].rsplit('-s',1)[0] for k in R): print(f"{c:16}",{h:round(sum(med(k,h) for k in R if k[0].rsplit('-s',1)[0]==c),2) for h in H})
print('\nafter reopening, medians'); 
for h in H: print(f"{h:9}",{f:round(st.median(o[h][0][f] for o in O.values() if h in o),2) for f in('open_ms','first_ms','old_us','stored_bytes')},'largest open',max(o[h][0]['open_ms'] for o in O.values() if h in o))
print('repeat spread, careful: median max/min',round(st.median(max(x['total_s'] for x in R[k]['careful'])/min(x['total_s'] for x in R[k]['careful']) for k in R),2))
