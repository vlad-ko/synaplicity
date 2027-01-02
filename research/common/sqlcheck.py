"""Both SQL versions against the hand answers and against listing every world. python3 sqlcheck.py 150"""
import sys,json,glob
from kernel import Listed,ask; from relational import Frontier,Relational; import vary
bad=n=0
for SQL in(Relational,Frontier):
    for f in sorted(glob.glob('domains/*.json')):
        d=json.load(open(f)); R=SQL(d)
        for q in d['questions']: n+=1; bad+=ask(R,q)['answer']!=q['expect']
    for seed in range(int(sys.argv[1])):
        m,qs=vary.model(seed); L,R=Listed(m),SQL(m)
        for q in qs: n+=1; bad+=L.answer(q)['answer']!=R.answer(q)['answer']
print('ok' if not bad else 'BAD',n,'SQL answers checked,',bad,'wrong'); sys.exit(bool(bad))
