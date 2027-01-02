"""F1. The 58 questions from #58 and random ones, against listing every world. python3 check.py 200"""
import glob,json,os,sys
from pieces import Situation
from kernel import Listed,ask
import memory,vary
bad=n=0
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../common/domains/*.json'))):
    d=json.load(open(f)); e=Situation(d)
    for q in d['questions']:
        n+=1; r=ask(e,q)
        if r['answer']!=q['expect']: bad+=1; print(q['id'],q['expect'],r)
print(f'{n-bad} of {n} questions from the four domains'); k=miss=0
for seed in range(int(sys.argv[1])):
    m,qs=vary.model(seed); L,e=Listed(m),Situation(m)
    for q in qs:
        k+=1; a,b=L.answer(q)['answer'],e.answer(q)['answer']
        if a!=b: miss+=1; print(seed,a,b,q) if miss<5 else None
print(f'{k-miss} of {k} random questions'); j=lie=0
for name in('warning','grappling','service'): # kept results under long streams of changes, against an engine that keeps nothing
    memory.SIZE[name]=8
    for kind in('sibling','new','hostile'):
        m,qs=memory.stream(name,kind,7,120); e=Situation(m); L=Listed(m) if name!='warning' else None
        for q in qs:
            j+=1; a=e.answer(q)['answer']; b=Situation(m).answer(q)['answer']; lie+=a!=b
            if name=='service': lie+=a!=L.answer(q)['answer']
print(f'{j-lie} of {j} answers from kept results match starting again. In the service streams, listing every world agrees too'); sys.exit(bool(bad+miss+lie))
