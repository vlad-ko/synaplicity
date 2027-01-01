"""Added after scoring. Repeats, and a rule with one number: list when the model has at most N unknowns, otherwise solve.
python3 skeptic.py cases.jsonl labels.json results.jsonl [repeats...]"""
import json,statistics as st,sys
C=[json.loads(l) for l in open(sys.argv[1])][:80]; L=json.load(open(sys.argv[2]))['labels']; n=[len(c['model']['unknowns']) for c in C]; print('unknowns: smallest',min(n),'median',st.median(n),'largest',max(n))
for f in sys.argv[3:]:
    R=[r for r in map(json.loads,open(f)) if 'case' in r][:80]; med=lambda r,k:st.median(x['ms'] for x in r['runs'][k]); wrong=sum(x['verdict']!=L[r['case']] for r in R for x in r['runs']['planner'])
    best=sum(min(med(r,k) for k in r['runs'] if k!='planner') for r in R); near=sum(med(r,'planner')<=1.5*min(med(r,k) for k in r['runs'] if k!='planner') for r in R); rule={N:round(sum(med(r,'list' if n[r['case']]<=N else 'solve') for r in R),1) for N in sorted(set(n))}
    print(f.split('/')[-1],'planner wrong',wrong,'within 1.5x',near,'total ms: planner',round(sum(med(r,'planner') for r in R),1),'list',round(sum(med(r,'list') for r in R),1),'solve',round(sum(med(r,'solve') for r in R),1),'perfect choice',round(best,1),'| one-number rule',rule)
    big=[r for r in R if n[r['case']]==max(n)]; print('   largest cases: list',round(st.median(med(r,'list') for r in big),2),'solve',round(st.median(med(r,'solve') for r in big),2),'planner',round(st.median(med(r,'planner') for r in big),2),len(big))
