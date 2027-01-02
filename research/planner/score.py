"""python3 score.py results.jsonl labels.json   labels: a list of expected verdicts in case order, and optionally dense: a list of true or false"""
import json,statistics as st,sys
R=[json.loads(l) for l in open(sys.argv[1])]; L=json.load(open(sys.argv[2])); lab=L['labels']; dense=L.get('dense') or [None]*len(lab); rows=[r for r in R if 'case' in r]; fixed=[k for k in rows[0]['runs'] if k!='planner']
ok=lambda v,want:v is not None and v!='stopped' and v==want
med=lambda r,k:st.median(x['ms'] for x in r['runs'][k]); out={}
def state(r,k):
    want=lab[r['case']]; vs=[x['verdict'] for x in r['runs'][k]]; return 'right' if all(ok(v,want) for v in vs) else 'wrong' if any(v not in(None,'stopped') and v!=want for v in vs) else 'unanswered'
def table(rs,name):
    n=len(rs); near=0; worst=[]
    for r in rs:
        good=[med(r,k) for k in r['runs'] if state(r,k)=='right' and k!='planner']; b=min(good) if good else None
        if state(r,'planner')=='right' and (b is None or med(r,'planner')<=1.5*b): near+=1
        elif b: worst.append((r['case'],round(med(r,'planner')/b,2),[k for k in fixed if state(r,k)=='right' and med(r,k)==b][0]))
    o=dict(cases=n,planner_within_1_5x=near,missed=worst)
    for k in rows[0]['runs']:
        t=[med(r,k) if state(r,k)=='right' else 5000 for r in rs]; o[k]=dict(wrong=sum(state(r,k)=='wrong' for r in rs),unanswered=sum(state(r,k)=='unanswered' for r in rs),total_ms=round(sum(t),1),median_ms=round(st.median(t),2),p95_ms=round(sorted(t)[max(0,-(-95*n//100)-1)],1),peak_mib=max(x['rss_mib'] for r in rs for x in r['runs'][k]),fastest=sum(state(r,k)=='right' and med(r,k)==min([med(r,j) for j in fixed if state(r,j)=='right'] or [0]) for r in rs) if k!='planner' else None)
    out[name]=o
S=[r for r in rows if r['part']!='check']; C=[r for r in rows if r['part']=='check']
table(S,'speed, all')
for d,n in((True,'speed, dense'),(False,'speed, not dense')):
    x=[r for r in S if dense[r['case']]==d]
    if x: table(x,n)
if C: table(C,'checks')
ways={}
for r in S: w=(json.loads(r['choice']) if isinstance(r['choice'],str) else r['choice'] or {}).get('way'); ways[w]=ways.get(w,0)+1
out['planner chose']=ways; i=0
for r in R:
    if 'stream' in r:
        want=[lab[c['case']] for c in rows if c['group']==r['stream']]; out.setdefault('streams',{})[r['stream']]={k:dict(right=all(v['verdict'] and [a for a,_ in v['verdict']]==want for v in vs),ms=round(st.median(sum(b for _,b in v['verdict']) if v['verdict'] else 5000*len(want) for v in vs),2)) for k,vs in r['runs'].items()}
print(json.dumps(out,indent=1))
