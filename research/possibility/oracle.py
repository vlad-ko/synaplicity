"""Second checker, deliberately unlike the first: one world at a time, support decided by searching backwards for a finite proof.
It shares no evaluation code or strategy with brute.py or the engines."""
from itertools import product
def true(f,w):
    if f is True or f is False: return f
    if type(f) is str: return w[f]
    a=[true(x,w) for x in f[1:]]
    return {'and':all(a),'or':any(a),'not':not a[0],'xor':sum(a)%2==1,'iff':a[0]==a[-1],'implies':(not a[0]) or a[-1],'one':sum(a)==1}[f[0]]
def in_force(case,v):
    def seen(r,branch=v['branch'],top=v['revision'] or len(case['log'])):
        if r['branch']==branch: return r['revision']<=top
        p=case['branches'][branch]; return bool(p) and seen(r,p[0],min(top,p[1]))
    rec=[r for r in case['log'] if seen(r) and r['id'] not in v['aside'] and (v['known'] is None or r['known']<=v['known'])]
    alive=lambda i: not any(r['kind']=='withdraw' and r['target']==i and alive(r['id']) for r in rec)
    return [r for r in rec if alive(r['id'])]
def verdict(case,v,c):
    rec=in_force(case,v); ev={r['id'] for r in rec if r['kind']=='evidence'}; n=k=0
    for bits in product((False,True),repeat=len(case['unknowns'])):
        w=dict(zip(case['unknowns'],bits))
        if not true(v['suppose'],w) or not all(true(r['says'],w) for r in rec if r['kind']=='evidence'): continue
        def proof(goal,using=()):
            if goal in using: return False # a proof may not lean on itself
            return any(all(proof(x[1:],using+(goal,)) if x[0]=='=' else x[1:] in ev if x[0]=='@' else not w[x[1:]] if x[0]=='!' else w[x] for x in r['when']) for r in rec if r['kind']=='rule' and r['for']==goal)
        n+=1; k+=proof(c)
    return dict(verdict='contradiction' if n==0 else 'necessary' if k==n else 'possible' if k else 'unsupported',worlds=n,supporting=k)
