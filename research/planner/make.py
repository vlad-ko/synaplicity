"""Practice bundle in the runner's format. Labels come from listing worlds where possible and otherwise from agreement. python3 make.py seed cases.jsonl"""
import json,os,sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../common',here+'/../foundations-claude']
from practice import cases
with open(sys.argv[2],'w') as f:
    for n,(name,dense,m,q) in enumerate(cases(int(sys.argv[1]),sizes=(4,7,10,13,16,19,23,30,45))): f.write(json.dumps(dict(model=m,question=q,group=None,part='speed',name=name,dense=dense))+'\n')
    for d in('warning','service','conversation','grappling'):
        D=json.load(open(f'{here}/../common/domains/{d}.json')); m={k:v for k,v in D.items() if k not in('about','questions')}
        for x in D['questions'][:5]: f.write(json.dumps(dict(model=m,question={k:x[k] for k in('ask','evidence','change','least','known') if k in x},group=d,part='check',label=x['expect']))+'\n')
