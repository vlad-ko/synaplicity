"""Touch sets and checks against trying every set and listing every world, in separate code. python3 check.py 150"""
import itertools,random,sys
from challenge import Challenger
from reality import Reality
from kernel import Listed
def slow(R,m,ask,ev,look):
    """The same question written out in the #60 language: one switch and one free value per rule."""
    U={**m['unknowns'],**{'?'+n:'bool' for n in R.rules},**{'!'+n:'bool' for n in R.rules}}; L=Listed(dict(steps=0,unknowns=U,rules={n:['if','?'+n,'!'+n,e] for n,e in R.rules.items()},evidence=m['evidence'])); ws=list(L.worlds(None)); ok=[w for w in ws if all(L.truth(m['evidence'][e]['says'],[w])[0] for e in ev)]; val=lambda w,x:bool(L.truth(x,[w])[0]); slips=[frozenset(n for n in R.rules if w[0]['?'+n]) for w in ok]
    base=[w for w,S in zip(ok,slips) if not S]; g={val(w,ask) for w in base}
    if len(g)!=1: return None
    a=g.pop(); bad={}; 
    for w,S in zip(ok,slips):
        if val(w,ask)!=a: bad.setdefault(S,[]).append(w)
    small=[S for S in bad if not any(T<S for T in bad)]; rows={}
    for n in look:
        q=n+'@0'; e={val(w,q) for w in base}
        if len(e)!=1: continue
        e=e.pop(); rows[q]=[('flips' if x=={not e} else 'same' if x=={e} else 'may') for T in small for x in [{val(w,q) for S,wl in bad.items() if S<=T for w in wl}]]
    return 'must' if a else 'ruled out',small,rows
if __name__=='__main__':
    n=bad=c=0
    for seed in range(int(sys.argv[1])):
        R=Reality(seed,roots=3,rules=4); r=random.Random(seed); v,_=R.happen(r.random()<.5,r); seen=r.sample(list(R.rules),2); m=R.model(v,seen); ev=list(m['evidence']); C=Challenger(m)
        for ask in R.roots+[x+'@0' for x in R.rules if x not in seen]:
            look=[x for x in R.rules if x not in seen and x+'@0'!=ask]; w=slow(R,m,ask,ev,look); a,S,done=C.touch_sets(ask,ev,10**6,99)
            if w is None: bad+=a in('must','ruled out'); continue
            n+=1; same=a==w[0] and done and {frozenset(x) for x in S}==set(w[1]); got={x['look']:x['says'] for x in C.checks(ask,ev,[sorted(T) for T in w[1]],[(x,0) for x in look])}; c+=sum(map(len,w[2].values())); ok=same and all(got.get(k,['same']*len(z) )==z for k,z in w[2].items()); bad+=not ok
            if not ok and bad<4: print(seed,ask,a,S,w,got)
    print('certain answers',n,'statements about checks',c,'wrong',bad); sys.exit(bool(bad))
