"""Invented worlds with one hidden cause the author of the model never wrote down."""
import random
def value(e,v):
    if isinstance(e,str): return v[e]
    if isinstance(e,(bool,int)): return e
    a=[value(x,v) for x in e[1:]]; o=e[0]
    return all(a) if o=='and' else any(a) if o=='or' else not a[0] if o=='not' else a[0]==a[1] if o=='=' else a[0]<=a[1] if o=='<=' else sum(map(bool,a)) if o=='count' else (a[1] if a[0] else a[2])
class Reality:
    def __init__(s,seed,roots=4,rules=8,touched=None):
        r=s.r=random.Random(seed); s.roots=[f'u{i}' for i in range(roots)]; names=list(s.roots); s.rules={}
        for i in range(rules):
            k=min(len(names),r.choice([1,2,2,3])); a=r.sample(names[-6:],min(k,len(names[-6:]))); a=[x if r.random()<.75 else ['not',x] for x in a]
            s.rules[f'r{i}']=a[0] if len(a)==1 else r.choice([['or',*a],['and',*a],['or',*a],['=',a[0],a[1]]] if len(a)==2 else [['or',*a],['and',*a],['<=',2,['count',*a]],['if',*a]]); names.append(f'r{i}')
        n=touched or r.choice([1,1,2,2,3]); s.touch={x:r.choice(['on','off','flip']) for x in r.sample(list(s.rules),n)}
    def happen(s,active,r=None):
        """-> everything that is true this time, and which rules did not behave as written"""
        r=r or s.r; v={u:r.random()<.5 for u in s.roots}; odd=set()
        for n,e in s.rules.items():
            w=bool(value(e,v)); x=w
            if active and n in s.touch: x={'on':True,'off':False,'flip':not w}[s.touch[n]]
            v[n]=x
            if x!=w: odd.add(n)
        return v,odd
    def model(s,v,seen): return dict(steps=0,unknowns={u:'bool' for u in s.roots},rules=s.rules,evidence={'saw '+n:dict(says=n+'@0' if v[n] else ['not',n+'@0']) for n in seen})
