"""After both freezes. Codex's questions and recorded answers, on both of my engines without changing them.
python3 compare.py <folder with domains/ and extra/> <Codex's stats.json>"""
import glob,itertools,json,os,sys,time
from pieces import Situation
from scalars import Blame,Fewest
from kernel import ask
from symbolic import Symbolic
root,stats=sys.argv[1:3]; S=json.load(open(stats))['cases']; n=dict(questions=0,evidence_selections=0,withdrawals=0); bad=[]
for f in sorted(glob.glob(root+'/*/*.json')):
    d=json.load(open(f)); E=Situation(d); Z=Symbolic(d); where=os.path.basename(os.path.dirname(f))
    for q in d['questions']:
        key=f"{where}/{q['id']}"; want=S[key]; n['questions']+=1
        for name,e in(('pieces',E),('solver',Z)):
            a=ask(e,q)['answer']
            if a!=want[0] or a!=q['expect']: bad.append((key,name,a,want[0],q['expect']))
        for k in range(len(q['evidence'])+1):
            for ev in itertools.combinations(q['evidence'],k):
                x={**q,'evidence':list(ev)}; n['evidence_selections']+=1; a,b=ask(E,x)['answer'],ask(Z,x)['answer']
                if a!=b: bad.append((key,ev,a,b))
        if want[0]=='must': # Codex's smallest withdrawal is my Fewest with every observation at price 1, and Blame lists all of them
            w=E.weigh(q,Fewest,None,{i:1 for i in q['evidence']})[False]; s=E.weigh(q,Blame,None,{i:frozenset([frozenset([i])]) for i in q['evidence']})[False]; n['withdrawals']+=1; mine=None if w==float('inf') else w; theirs=None if want[1] is None else len(want[1])
            if mine!=theirs or theirs is not None and frozenset(want[1]) not in s: bad.append((key,'withdrawal',mine,want[1],[sorted(x) for x in s]))
print(n,'disagreements',len(bad)); [print(b) for b in bad]
d=json.load(open(root+'/domains/service.json')); q=next(q for q in d['questions'] if q['id']=='s4')
for k in(0,10,100,1000): # Codex's losing case: switches that nothing uses
    m={**d,'unknowns':{**d['unknowns'],**{f'unused{i}':'bool' for i in range(k)}}}; t=time.perf_counter(); a=Situation(m).answer(q)['answer']; print(k,'unused switches:',a,round(1000*(time.perf_counter()-t),2),'ms')
sys.path.insert(0,os.path.dirname(stats)); import finite
d=json.load(open(root+'/domains/warning.json')); q=next(q for q in d['questions'] if q['id']=='w5'); N=len(q['evidence']); idx=[finite.index(r,N) for r in finite.compile_case(d,q)]; E=Situation(d); qs=[{**q,'evidence':[x for i,x in enumerate(q['evidence']) if m>>i&1]} for m in range(1<<N)]; [E.answer(x) for x in qs]
for name,f in(('bits',lambda:[finite.answer(q,idx,m) for m in range(1<<N)]),('pieces, kept',lambda:[E.answer(x) for x in qs])): t=time.perf_counter(); [f() for _ in range(200)]; print('one warning question, evidence switched on and off,',name,round(1e6*(time.perf_counter()-t)/200/(1<<N),1),'microseconds each')
