"""Separate reference for local.py: the same definitions, by listing worlds, on tiny cases. python3 ref.py 1000"""
import collections,importlib.util,itertools,json,os,random,sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../relations',here+'/../planner']
sp=importlib.util.spec_from_file_location('rc',here+'/../relations/check.py'); rc=importlib.util.module_from_spec(sp); sp.loader.exec_module(rc); CLASH='clash'
def plain(rules,on,q):
    base=[r for r in rules if r[3] is None or r[3] in on]; E={u for r in base for u in r[2]}
    pick=lambda U:[r for r in base if not set(r[2])&U]
    def est(R):
        W=rc.worlds(R)
        if W.any(): return {e for e in E if not(W&~rc.true(e)).any()}
        got=set(); n=-1
        while n!=len(got):
            n=len(got)
            for H,N,_,_ in R:
                if all(rc.read(x) is not None or x in got for x in N): got|={h for h in H if h!=CLASH and rc.read(h) is None}
        return E&(got|{e for e in E if rc.read(e) is not None}) # a comparison used as an exception counts as possible
    hi=set(E)
    while True:
        lo=est(pick(hi)); new=est(pick(lo))
        if new==hi: break
        hi=new
    def say(R): W=rc.worlds(R); t=rc.true(q); y=(W&t).any(); n=(W&~t).any(); return 'must' if y and not n else 'ruled out' if n and not y else 'open' if y else None
    a,b=say(pick(hi)),say(pick(lo))
    return (None,pick(hi)) if a is None else (a if a in('must','ruled out') or a==b else 'undecided',None)
def value(rules,q):
    W=[w for w in dict.fromkeys(r[3] for r in rules) if w]; a,low=plain(rules,W,q)
    if a: return a
    bad=[]
    for k in range(len(W)+1):
        for c in itertools.combinations(W,k):
            if not any(set(b)<=set(c) for b in bad) and not rc.worlds([r for r in low if r[3] is None or r[3] in c]).any(): bad.append(c)
    if () in bad: return 'broken'
    fixes=[set(c) for k in range(len(W)+1) for c in itertools.combinations(W,k) if all(set(c)&set(b) for b in bad)]; fixes=[f for f in fixes if not any(g<f for g in fixes)]
    out={plain(rules,[w for w in W if w not in f],q)[0] or 'undecided' for f in fixes}; return out.pop() if len(out)==1 else 'depends'
def main(count,start):
    from local import Net,norm,answer
    T=collections.Counter(); A=collections.Counter()
    for seed in range(start,start+count):
        r=random.Random(seed); rules=[(H,N,[u for u in U if rc.read(u) is None],w if r.random()<.85 else None) for H,N,U,w in rc.case(r,r.random()<.7)][:7]; rules+=[(['clash'],r.sample(rc.P,2),[],'c')] if r.random()<.4 else []
        R=[(x,w) for H,N,U,w in rules for x in norm((H,N,U))]; net=Net([x for x,_ in R],[w for _,w in R])
        for q in(r.choice(rc.P),rc.rel(r)):
            a=answer(net,q)[0]; mine=Net(*zip(*[(x,w) for x,w in R])); w=value(rules,q); T['questions']+=1; T['region size']+=len(net.region(__import__('local').split(q)[0])); T['rules']+=len(R)
            # on the rules local.py calls relevant they must agree. On all of them, trouble elsewhere may only make the reference vaguer
            I=net.region(__import__('local').split(q)[0]); near=[back(R[i]) for i in I]; ok=value(near,q)==a and (a==w or w in('broken','undecided','depends')); T['wrong']+=not ok; T['firmer, because of trouble elsewhere']+=ok and a!=w; A[a]+=1
            if not ok and T['wrong']<4: print('WRONG',seed,q,'mine',a,'reference',w,rules)
    return dict(T),dict(A)
def back(x):
    """An engine rule back to text."""
    (H,N,U),w=x; t=lambda z:z if isinstance(z,str) else f'{z[1]} {"!="} {z[2]} + {z[3]}' if z[0]=='!=' else f'{z[0]} <= {z[1]} {"+" if z[2]>=0 else "-"} {abs(z[2])}'; return [t(h) for h in H],[t(n) for n in N],list(U),w
if __name__=='__main__':
    a,b=main(int(sys.argv[1]),int(sys.argv[2]) if sys.argv[2:] else 0); print(json.dumps(a)); print(json.dumps(b)); sys.exit(bool(a['wrong']))
