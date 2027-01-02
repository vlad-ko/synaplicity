"""After both were published. My frozen bets on Codex's generator. python3 compare.py <folder with Codex's study.py>"""
import sys
import numpy as np
from links import neighbours,direct,report
sys.path.append(sys.argv[1]); from study import block,PAIRS,LINKS,OTHER,CONDITIONS
def score(x,ctx,bet):
    if bet=='neighbours within a condition, added later': o=np.argsort(ctx,kind='stable'); x=x[o]; ctx=ctx[o]
    f=direct if bet=='direct, ignoring conditions' else neighbours
    return np.array([f(x[:,i],x[:,j])[-1] if f is direct or bet=='neighbours, ignoring conditions' else f(x[:,i],x[:,j],ctx)[-1] for i,j in PAIRS])
print('domain condition bet | planted links found, runs with any other link, other links')
for d in(0,1):
    for c in CONDITIONS:
        for bet in('direct, ignoring conditions','neighbours, ignoring conditions','neighbours, same condition only','neighbours within a condition, added later'):
            hit=runs=extra=0; want=LINKS if c=='stable' else set(); late=0
            for s in range(100):
                b=[block(d,c,s,t)[:2] for t in(0,1)]
                if c=='shift': got=[{PAIRS[k] for k in report(score(x,z,bet))} for x,z in b]; hit+=len(got[0]&LINKS); late+=len(got[1]&OTHER); n=len(got[0]-LINKS)+len(got[1]-OTHER) # each block is its own version
                else: got={PAIRS[k] for k in report(score(np.vstack([x for x,_ in b]),np.concatenate([z for _,z in b]),bet))}; hit+=len(got&want); n=len(got-want)
                runs+=n>0; extra+=n
            print(d,c,bet,'|',f'{hit}/200' if c in('stable','shift') else '-',f'then new partners {late}/200' if c=='shift' else '',runs,extra)
