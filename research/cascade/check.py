"""K2. Against #88's exact check, on small cases without quantities. python3 check.py 300 [first seed]"""
import collections,importlib.util,json,random,sys
from whole import *
sp=importlib.util.spec_from_file_location('check88',here+'/../scope/check.py'); c8=importlib.util.module_from_spec(sp); sp.loader.exec_module(c8)
import itertools,local
def follow(R): # plain definition, shares nothing with whole.py
    got=set(); n=-1
    while n!=len(got):
        n=len(got)
        for h,N,U,w in R:
            if all(x in got for x in N): got.add(h)
    return got
def sides(R):
    """What certainly follows, and what might, when exceptions can go round in circles."""
    hi={h for h,*_ in R}|{x for r in R for x in r[2]}
    while True:
        lo=follow([r for r in R if not r[2]&hi]); new=follow([r for r in R if not r[2]&lo])
        if new==hi: return lo,hi
        hi=new
def smallest(S): S=sorted(set(S),key=len); out=[]; [out.append(a) for a in S if not any(b<=a for b in out)]; return out
def reasons(R,x):
    """Every smallest set of records that derives x, by repeating until nothing new turns up."""
    G={}; more=True
    while more:
        more=False
        for h,N,U,w in R:
            if all(n in G for n in N):
                new=[frozenset([w] if w else [])]
                for n in N: new=smallest([a|b for a in new for b in G[n]])
                new=smallest([*G.get(h,[]),*new])
                if set(new)!=set(G.get(h,[])): G[h]=new; more=True
    return G.get(x,[])
def ways(C):
    """Every smallest way to break all of them."""
    F=[frozenset()]
    for c in C: F=smallest([f if f&c else f|{w} for f in F for w in ([0] if f&c else c)])
    return F
def follows(rules,q,depth=0,seen=None):
    """Settle every dispute every smallest way, and any dispute that brings to light, and see whether q follows each time."""
    seen={} if seen is None else seen; k=frozenset(rules)
    if k in seen: return seen[k]
    lo,hi=sides(rules); seen[k]={'either'}
    if CLASH not in lo: out={'follows' if q in lo else 'either' if q in hi else "doesn't follow"}
    else:
        C=reasons([r for r in rules if not r[2]&hi],CLASH); out=set()
        if frozenset() in C: out={'either'}
        else:
            for f in ways(C): out|=follows([r for r in rules if r[3] not in f],q,depth+1,seen)
    seen[k]=out; return out
def value(s,q,limit=400):
    s.conflicts=[]; o=follows([(h,frozenset(N),frozenset(U),w) for (H,N,U),w in zip(s.rules,s.switch) for h in H],q[0]); return o.pop() if len(o)==1 else 'either'
old=local.Net.value; local.Net.value=value
def kind(a): return a if a in('follows',"doesn't follow") else None
def main(count,start,say=True):
    T=collections.Counter()
    for seed in range(start,start+count):
        r=random.Random(seed); own,qn,job,tight,loose=c8.company(r,False); G=loose if r.random()<.3 else tight; ev,_=c8.run(random.Random(seed+1),own,job,G); when=c8.deliver(r,ev,own); now=r.uniform(1,6); day=r.randint(1,min(4,int(now))); seen=[e for t,e in sorted(when,key=lambda x:x[0]) if t<=now or e[0]=='owner' and e[2]<=day]; D=c8.desk(G,seen); End=c8.desk(G,ev); late=D.services-D.complete(day); W=from_desk(D,day)
        for q in [x for v in own.values() for x in v]:
            mine=W.says(q); end=kind(c8.answer(c8.Net(*End.table(day)[:2]),q)[0]); ok,a=D.sure(q,day) if late else (True,D.now(q,day)[0]); T['questions']+=1; T['someone late']+=bool(late); T['settled here']+=mine is not None
            e=End.table(day)[:2]; n=c8.Net(*e); n=n.part(n.region((q,))); v=old(n,(q,)); T['#88 calls it a dispute though it follows every way']+=v in('depends','undecided') and end=='follows'
            bad=mine is not None and (end!=mine or ok and kind(a)!=mine or ok is False and any(kind(x)!=mine for x in a)); T['wrong']+=bad
            if bad and say and T['wrong']<4: print('WRONG',seed,q,mine,'end',end,'#88',ok,a)
            if ok and late: k=kind(a); T['#88 settles']+=1; T['both settle']+=mine is not None; T['#88 settles it as a dispute']+=k is None; T['missed, and not a dispute']+=mine is None and k is not None
            if late and mine is not None and not ok: T['settled here only']+=1
            T['#88 ran out']+=ok is None
    return dict(T)
if __name__=='__main__':
    a=main(int(sys.argv[1]),int(sys.argv[2]) if sys.argv[2:] else 0); print(json.dumps(a)); sys.exit(bool(a['wrong']))
