"""Evidence streams. Each one is a starting case followed by events: corrections, restorations, new evidence, new rules, questions now and
questions about earlier versions. Training and held-out streams use different seeds, sizes, event mixes and, for some, different kinds of case."""
import sys,os,random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','possibility'))
from case import names,load
from families import F,finish,lit
def grid(n,seed=0):
    """A long narrow network, 4 across. A node works when it is healthy and a neighbour behind it works."""
    g=random.Random(seed); U=[]; ev=[]; h={}; rows=n//8
    for r in range(rows):
        for k in range(4):
            a,x=f'ok{r}.{k}',f'up{r}.{k}'; U+=[a,x]; h[a]=g.random()<.85; back=[f'up{r-1}.{j}' for j in(k-1,k,k+1) if 0<=j<4] if r else []
            h[x]=h[a] and (any(h[b] for b in back) if r else True); ev.append(['iff',x,['and',a,['or']+back] if r else a])
            if g.random()<.35: ev.append(lit(x,h[x]))
    return finish(U,ev,[('C',[f'up{rows-1}.0']),('C',[f'up{rows-1}.3'])])
def checks(n,seed=0):
    """Readings covered by overlapping parity checks, as in error-correcting records. Local, but awkward for clause-based solvers."""
    g=random.Random(seed); U=[f'bit{i}' for i in range(n)]; h={u:g.random()<.5 for u in U}; ev=[]
    for i in range(0,n-8): s=[U[i]]+g.sample(U[i+1:i+9],3); x=['xor']+s; ev.append(x if sum(h[u] for u in s)%2 else ['not',x])
    ev+=[lit(u,h[u]) for u in U if g.random()<.1]
    return finish(U,ev,[('C',[U[0],U[-1]]),('C',[U[n//2]])])
def shifts(n,seed=0):
    """Not used in training. Each person holds exactly one of four shifts, and some pairs must not share one."""
    g=random.Random(seed); P=n//4; h={}; U=[]; ev=[]
    for p in range(P):
        s=[f'p{p}.{k}' for k in range(4)]; U+=s; t=g.randrange(4); h.update({u:i==t for i,u in enumerate(s)}); ev.append(['one']+s)
        if g.random()<.2: ev.append(s[t])
    for _ in range(int(1.6*P)):
        a=g.randrange(P); b=max(0,a-g.randrange(1,12))
        if a!=b and not any(h[f'p{a}.{k}'] and h[f'p{b}.{k}'] for k in range(4)): ev+=[['or',['not',f'p{a}.{k}'],['not',f'p{b}.{k}']] for k in range(4)]
    return finish(U,ev,[('C',[U[0]]),('C',[U[-1],U[-6]])])
def linked(k,links,seed=0):
    from portfolio import portfolio
    return portfolio(k,links,seed)
KIND=dict(F,grid=grid,checks=checks,shifts=shifts)
def world(c):
    """One world that fits the starting evidence, so later evidence can be mostly true."""
    from satengine import Sat; from case import V
    s=Sat(c); assert s.sol.solve(s.assume(V())); m=set(s.sol.get_model()); return {u:s.u[u] in m for u in c['unknowns']}
def holds(f,h):
    if isinstance(f,bool): return f
    if isinstance(f,str): return h[f]
    a=[holds(x,h) for x in f[1:]]; op=f[0]
    return not a[0] if op=='not' else all(a) if op=='and' else any(a) if op=='or' else sum(a)%2==1 if op=='xor' else a[0]==a[1] if op=='iff' else (not a[0]) or a[1] if op=='implies' else sum(a)==1
def make(kind,size,seed,events,mix):
    """mix: relative weights of fix (withdraw or restore), ask, new (an unseen question), past, add (evidence), rule. focus: how many questions are live at once.
    close: share of corrections that land near a live question, as they would when people are working on it."""
    c=linked(*size,seed) if kind=='linked' else KIND[kind](size,seed); g=random.Random(seed*7+1); h=world(c); mix=dict(dict(fix=40,ask=45,new=1,past=8,add=3,rule=1,focus=2,close=0),**mix); focus=mix.pop('focus'); close=mix.pop('close')
    start=[dict(id=r['id'],kind=r['kind'],**({'says':r['says']} if r['kind']=='evidence' else {'for':r['for'],'when':r['when']})) for r in c['log']]
    ev=[r['id'] for r in start if r['kind']=='evidence']; rules=[r['id'] for r in start if r['kind']=='rule']; near=[sorted(names(r['says'])) for r in start if r['kind']=='evidence' and len(names(r['says']))>1]; C=sorted(c['conclusions']); off=set(); wrong=[]; bad=set(); out=[]; version=0; born=dict.fromkeys(C,0); nid=0
    true=lambda u:u if h[u] else '!'+u
    def rule(new):
        nonlocal nid
        nid+=1; us=g.sample(s:=g.choice(near),min(len(s),g.choice((1,1,2)))); when=[true(u) if g.random()<.85 else true(u)[1:] if not h[u] else '!'+u for u in us]
        if g.random()<.15: when.append('='+g.choice(C)) # may lean on another conclusion
        if g.random()<.1: when.append('@'+g.choice(ev)) # or on a record being in force
        name=f'Q{nid}' if new else g.choice(C); born.setdefault(name,version+1)
        if name not in C: C.append(name)
        return dict(id=f'n{nid}',kind='rule',**{'for':name},when=when)
    def question(): # a conclusion, sometimes under a supposition about an unknown the store may have forgotten
        return [g.choice(C),([] if g.random()<.6 else [true(u) for u in g.sample(sorted(h),1)])]
    touch={}; says={r['id']:names(r['says']) for r in start if r['kind']=='evidence'}; defs={}
    for i,us in says.items():
        for u in us: touch.setdefault(u,[]).append(i)
    for r in start:
        if r['kind']=='rule': defs.setdefault(r['for'],set()).update(x.lstrip('!') for x in r['when'] if x[0] not in '=@')
    def around(q): # records within two steps of a question
        us=set(defs.get(q[0],()))|{x.lstrip('!') for x in q[1]}; ids=set()
        for _ in range(2): ids|={i for u in us for i in touch.get(u,())}; us|=set().union(*[says[i] for i in ids]) if ids else set()
        return sorted(ids)
    live=[]
    for _ in range(4): r=rule(True); start.append(r); rules.append(r['id']); born[r['for']]=0
    while len(live)<focus: live.append(question())
    kinds=sorted(mix); w=[mix[k] for k in kinds]
    for _ in range(events):
        k=g.choices(kinds,w)[0]
        if k=='fix':
            pool=ev if g.random()<.97 else rules; hot=around(g.choice(live)) if close and g.random()<close else None; pool=hot or pool; x=wrong.pop() if wrong and g.random()<.5 else g.choice(sorted(off&set(hot)) if hot and off&set(hot) else sorted(off)) if off and g.random()<.45 and not (hot and not off&set(hot)) else g.choice(pool); 
            if x in off and x in bad: x=g.choice(ev) # a false claim stays withdrawn
            version+=1; off^={x}; out.append(['set',x,x not in off])
        elif k=='add':
            nid+=1; s=g.choice(near) if g.random()<.8 else g.sample(sorted(h),2); us=g.sample(s,min(len(s),2)); f=['or']+[lit(u,h[u] if g.random()<.7 else not h[u]) for u in us] if g.random()<.6 else lit(us[0],h[us[0]])
            if not holds(f,h) and g.random()<.9: f=['not',f] # one in ten false claims slips through, and is usually withdrawn soon after
            r=dict(id=f'n{nid}',kind='evidence',says=f); ev.append(r['id']); version+=1; out.append(['add',r]); holds(f,h) or (wrong.append(r['id']),bad.add(r['id']))
        elif k=='rule': r=rule(g.random()<.7); rules.append(r['id']); defs.setdefault(r['for'],set()).update(x.lstrip('!') for x in r['when'] if x[0] not in '=@'); version+=1; out.append(['add',r])
        elif k=='ask': out.append(['ask',*g.choice(live)])
        elif k=='new': live[g.randrange(len(live))]=q=question(); out.append(['ask',*q])
        else:
            q=g.choice(live) if g.random()<.7 else question(); lo=born[q[0]]
            if lo<=version: out.append(['past',g.randint(lo,version),*q])
    return dict(name=f"{kind}-{'-'.join(map(str,size)) if isinstance(size,(tuple,list)) else size}-s{seed}",unknowns=c['unknowns'],start=start,events=out)

MIX=dict(mixed={},steady=dict(fix=50,ask=50,new=.1,past=2,add=.5,rule=.05),clustered=dict(fix=50,ask=45,new=.5,past=4,add=1,rule=.2,close=.8),archive=dict(fix=20,ask=15,new=1,past=60,add=3,rule=1),scatter=dict(fix=40,ask=5,new=45,past=5,add=4,rule=1,close=.3))
TRAIN=[('weak',30),('linked',(4,6)),('linked',(8,3)),('linked',(32,1)),('shared',1000),('shared',8000),('grid',400),('grid',4000),('checks',100),('checks',1000),('otel',300),('otel',1200),('parity',60),('adversarial',40)] # seed 0
HELD=[('linked',(16,3)),('linked',(32,3)),('linked',(24,2)),('shared',4000),('shared',16000),('otel',600),('otel',1800),('weak',80),('weak',200),('adversarial',60),('adversarial',150),('parity',120),('grid',1600),('grid',8000),('checks',300),('checks',2000),('shifts',200),('shifts',2000)]
def held():
    """Every held-out stream: each case under each mix, with fresh seeds, plus four long steady streams that give a summary time to pay back."""
    out=[(k,z,1000+17*i+j,m,3000) for i,(k,z) in enumerate(HELD) for j,m in enumerate(MIX)]
    return out+[(k,z,3000+i,'steady',30000) for i,(k,z) in enumerate([('shared',4000),('grid',1600),('checks',300),('linked',(24,2))])]
def fresh():
    """Second round, seeds never used before. Scores the fix for the slow tail that the first round exposed."""
    return [(k,z,9000+17*i+j,m,3000) for i,(k,z) in enumerate(HELD) for j,m in enumerate(MIX)]
def build(spec):
    k,z,seed,m,n=spec; g=random.Random(seed); mix={a:b if a in('close','focus') else b*g.uniform(.6,1.5) for a,b in dict(dict(fix=40,ask=45,new=1,past=8,add=3,rule=1),**MIX[m]).items()}; mix['focus']=g.choice((1,2,4))
    s=make(k,z,seed,n,mix); s['mix']=m; return s
