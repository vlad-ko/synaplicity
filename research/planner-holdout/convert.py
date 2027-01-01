"""Codex's released bundle in the frozen runner's format. Cases and answers go to different files, and the runner is only ever given the cases.
python3 convert.py <unzipped bundle> cases.jsonl labels.json"""
import json,sys
src,cases,labels=sys.argv[1:4]; rows=lambda n:[json.loads(l) for l in open(f'{src}/{n}') if l.strip()]
with open(cases,'w') as f:
    for m,q in rows('inputs.jsonl'): f.write(json.dumps(dict(model=m,question=q,group=None,part='speed'))+'\n')
    C=rows('controls.jsonl')
    for i,(m,q,_) in enumerate(C): f.write(json.dumps(dict(model=m,question=q,group=f'group {i//5+1}',part='check'))+'\n')
K=rows('key.jsonl'); json.dump(dict(labels=[k[0] for k in K]+[c[2] for c in C],dense=[k[2] for k in K]+[None]*len(C),theme=[k[1] for k in K]+[None]*len(C)),open(labels,'w'))
