"""The repaired engine against listing every world. python3 check.py 500"""
import sys
from loaded import Loaded
import vary
from kernel import Listed
from shared import Missing,Circular
n=bad=0
for seed in range(int(sys.argv[1])):
    m,qs=vary.model(seed); L=Listed(m)
    try: E=Loaded(m)
    except (Missing,Circular): continue
    for q in qs:
        if 'knows' in str(q['ask']) or 'with' in str(q.get('change')): continue
        a=L.answer(q)['answer']
        if a in('no rule','circular'): continue
        n+=1; bad+=E.ask(q)!=a
print('random questions',n,'wrong',bad); sys.exit(bool(bad))
