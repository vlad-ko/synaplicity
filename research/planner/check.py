"""Every method against hand answers and against listing every world in separate code. python3 check.py 500"""
import os,sys,json,glob
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../common',here+'/../foundations-claude']
from methods import *; from kernel import Listed,ask; import vary
class E:
    def __init__(s,m,f,warm=False): s.m=m; s.f=f; s.G=Graph() if warm else None; s.keep=Sat(s.G) if warm else None
    def answer(s,q):
        try:
            Q=Question(s.G or Graph(),s.m,q,fix=not('pin' in q and 'knows' in str(q)) and s.G is None); return dict(answer=verdict(*(s.f(Q,s.keep) if s.keep else s.f(Q))))
        except Missing as x: return dict(answer='no rule')
        except Circular: return dict(answer='circular')
bad=0
for f in glob.glob(here+'/../common/domains/*.json'):
    d=json.load(open(f))
    for name,e in(('list',E(d,by_list)),('sat',E(d,by_sat)),('warm',E(d,by_sat,True))):
        for q in d['questions']:
            a=ask(e,q)['answer']
            if a!=q['expect']: bad+=1; print(name,q['id'],a,q['expect'])
n=0
for seed in range(int(sys.argv[1])):
    m,qs=vary.model(seed); L=Listed(m); es=[('list',E(m,by_list)),('sat',E(m,by_sat)),('warm',E(m,by_sat,True))]
    for q in qs:
        want=L.answer(q)['answer']; n+=1
        for name,e in es:
            a=e.answer(q)['answer']
            if a!=want:
                bad+=1
                if bad<6: print(name,seed,a,want,json.dumps(q))
import planner
from run import smallest,Kept,METHODS
import memory,random
k=Kept(); j=0
for seed in range(int(sys.argv[1])//2): # one engine kept across many different models whose names mean different things each time
    m,qs=vary.model(seed); L=Listed(m)
    for q in qs: j+=1; want=L.answer(q)['answer']; bad+=k.answer(m,q)!=want; bad+=planner.answer(m,q)!=want
print(n,'random questions for list, solve and kept solve.',j,'more across changing models for the planner, fresh and kept. Wrong:',bad); sys.exit(bool(bad))
