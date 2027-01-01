"""Added after scoring, exploratory. The planner against the one-number rule on new practice cases with unknowns that turn out not to matter.
python3 broad.py cases.jsonl"""
import json,os,statistics as st,sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../planner',here+'/../common',here+'/../foundations-claude']
import run; from attempt import attempt
C=[c for c in map(json.loads,open(sys.argv[1])) if c['part']=='speed']; rows=[]
for c in C:
    r={k:[attempt(run.METHODS[k],c['model'],c['question']) for _ in range(3)] for k in('planner','list','solve')}; v={x['verdict'] for k in r for x in r[k] if x['verdict'] is not None}; rows.append((len(c['model']['unknowns']),{k:st.median(x['ms'] if x['verdict'] is not None else 5000 for x in r[k]) for k in r},len(v)))
print(len(rows),'cases, disagreements',sum(v!=1 for *_,v in rows)); T=lambda f:round(sum(f(n,m) for n,m,_ in rows)); print('total ms: planner',T(lambda n,m:m['planner']),'solve',T(lambda n,m:m['solve']),'list (5000 when unanswered)',T(lambda n,m:m['list']),'perfect choice',T(lambda n,m:min(m['list'],m['solve'])))
print('one-number rule',{N:T(lambda n,m:m['list'] if n<=N else m['solve']) for N in(8,10,12,15,18,20,25)})
near=lambda f:sum(f(n,m)<=1.5*min(m['list'],m['solve']) for n,m,_ in rows); print('within 1.5x: planner',near(lambda n,m:m['planner']),'solve',near(lambda n,m:m['solve']),'rule at 12',near(lambda n,m:m['list'] if n<=12 else m['solve']),'rule at 15',near(lambda n,m:m['list'] if n<=15 else m['solve']))
