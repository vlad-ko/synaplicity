"""D1. Six domains, one engine, hand labels. python3 domains.py [path to Codex's #80 cases.json]"""
import json,os,sys
from relate import *
here=os.path.dirname(os.path.abspath(__file__))
def mine():
    bad=n=0
    for c in json.load(open(here+'/cases.json')):
        R=Rules([tuple(r) for r in c['rules']]); Q=Question(R); X=Question(R,'solver'); on=set(c['start']); rows=[]
        for q,w in c['ask']: rows.append((q,w,Q.ask(q,on),X.ask(q,on)))
        for s,x,q,w in c['then']: (on.add if s=='+' else on.discard)(x); rows.append((f'{s}{x}: {q}',w,Q.ask(q,on),X.ask(q,on)))
        if c['conflict']: k=Question(R).conflicts(sorted({*c['start'],*c['conflict']}))[0]; rows.append(('smallest conflict',c['conflict'],k[0] if k else None,c['conflict']))
        for r in rows:
            n+=1
            if not r[1]==r[2]==r[3]: bad+=1; print(c['domain'],r)
    print(f'{n-bad} of {n} labels match'); return bad
if __name__=='__main__': sys.exit(bool(mine()))
