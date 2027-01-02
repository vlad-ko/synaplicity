"""G1 to G3, X1 to X3, I1 against listing every world with NumPy. python3 check.py 1000 [first seed]"""
import collections,json,random,sys,os
import numpy as np
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../planner',here+'/../common']
from relate import *
N=9; Q=['a','b','d']; P=['p','q','r','s']
ax=np.arange(-N,N+1); g=np.meshgrid(ax,ax,ax,indexing='ij'); VAL={'0':0,**{n:x.ravel()[:,None] for n,x in zip(Q,g)}}; BIT={n:((np.arange(16)>>i)&1).astype(bool)[None,:] for i,n in enumerate(P)}; SHAPE=(len(ax)**3,16)
def read(t):
    """Separate reading of the same text."""
    for op in('<=','>=','!=','<','>','='):
        if op in t: a,b=t.split(op); return op,term(a),term(b)
    return None
def term(t):
    v=0; sign=1
    for w in t.replace('+',' + ').replace('-',' - ').split():
        if w in '+-': sign=1 if w=='+' else -1
        else: v=v+sign*(int(w) if w.isdigit() else VAL[w]); sign=1
    return v
def true(t):
    r=read(t)
    if r is None: return BIT[t]
    op,a,b=r; return {'<=':a<=b,'>=':a>=b,'!=':a!=b,'<':a<b,'>':a>b,'=':a==b}[op] if not np.isscalar(a<=b) else np.array([[bool(eval(f'{a}{"==" if op=="=" else op}{b}'))]])
def worlds(rules):
    W=np.ones(SHAPE,bool)
    for H,Nd,U,_ in rules:
        n=np.ones((1,1),bool)
        for x in Nd: n=n&true(x)
        for h in H: W&=~n|(np.zeros((1,1),bool) if h==CLASH else true(h))
    return W
def brute(rules,on,q):
    """Exceptions by the textbook alternating definition, every consequence by listing worlds."""
    base=[r for r in rules if r[3] is None or r[3] in on]; E={u for r in base for u in r[2]}
    def follows(U): W=worlds([r for r in base if not set(r[2])&U]); return {e for e in E if not (W&~true(e)).any()}
    def say(U):
        W=worlds([r for r in base if not set(r[2])&U]); t=true(q); y=(W&t).any(); n=(W&~t).any(); return 'must' if y and not n else 'ruled out' if n and not y else 'open' if y else 'contradiction'
    hi=set(E)
    while True:
        lo=follows(hi); new=follows(lo)
        if new==hi: break
        hi=new
    a,b=say(hi),say(lo); return a if a==b or a in('must','ruled out','contradiction') else 'undecided'
def rel(r,ops=('<=','<','=','>=','!=')):
    x,y=r.sample(Q+['0'],2); c=r.randint(0,2); op=r.choice(ops)
    if x=='0': x,y=y,x
    return f'{x} {op} {c}' if y=='0' else f'{x} {op} {y} {r.choice("+-")} {c}'
def case(r,exceptions=True):
    R=[]; n=r.randint(3,9)
    for i in range(n):
        z=r.random(); H=[rel(r) if r.random()<.5 else CLASH if r.random()<.12 else r.choice(P)]; Nd=[] if z<.45 else [rel(r) if r.random()<.5 else r.choice(P) for _ in range(r.choice([1,1,2]))]; U=[rel(r,('<=','=','!=')) if r.random()<.3 else r.choice(P) for _ in range(r.choice([0,0,0,1,1]))] if exceptions else []; R.append((H,Nd,U,f'w{i}'))
    return R
def old(rules,on,q):
    """#66's planner on a small range. It has no 'unless', so only for rules without."""
    import planner
    T=lambda t:(lambda r:t if r is None else ['=' if r[0]=='=' else r[0],r[1],r[2]])(rd(t))
    def rd(t):
        for op in('<=','>=','!=','<','>','='):
            if op in t: a,b=t.split(op); return op,tm(a),tm(b)
    def tm(t):
        v=None; sg='+'
        for w in t.replace('+',' + ').replace('-',' - ').split():
            if w in '+-': sg=w; continue
            x=int(w) if w.isdigit() else w; v=x if v is None and sg=='+' else [sg,0 if v is None else v,x]; sg='+'
        return v
    def ex(t):
        r=rd(t)
        if r is None: return t
        op,a,b=r; return {'<=':['<=',a,b],'<':['<',a,b],'>=':['<=',b,a],'>':['<',b,a],'=':['=',a,b],'!=':['not',['=',a,b]]}[op]
    ev={}
    for i,(H,Nd,U,w) in enumerate(rules):
        if w in on: ev[str(i)]=dict(says=['or',*[['not',ex(n)] for n in Nd],['and',*[False if h==CLASH else ex(h) for h in H]]])
    m=dict(steps=0,unknowns={**{x:[-N,N] for x in Q},**{p:'bool' for p in P}},rules={},evidence=ev); return planner.answer(m,dict(ask=ex(q),evidence=list(ev)))
class Z3:
    name='z3'
    def __init__(s,R):
        import z3; s.z=z3; s.S=z3.Solver(); s.on=[z3.Bool(f'on{i}') for i in range(len(R.rules))]
        for (H,Nd,_),a in zip(R.rules,s.on):
            for h in H: s.S.add(z3.Or(z3.Not(a),*[z3.Not(s.lit(n)) for n in Nd],*([] if h==CLASH else [s.lit(h)] if isinstance(h,str) or h[0]!='!=' else [s.v(h[1])-s.v(h[2])!=h[3]])))
    def v(s,x): return s.z.IntVal(0) if x==ZERO else s.z.Int('n '+x)
    def lit(s,x): return s.z.Bool('s '+x) if isinstance(x,str) else s.v(x[0])-s.v(x[1])<=x[2]
    def possible(s,active,more=()): return s.S.check(*[s.on[i] for i in active],*more)==s.z.sat
    def verdict(s,active,q): l=[s.lit(x) for x in q]; yes=s.possible(active,l); no=s.possible(active,[s.z.Not(s.z.And(*l))]); return 'must' if yes and not no else 'ruled out' if no and not yes else 'open' if yes else 'contradiction'
class Z3E(Z3):
    def lit(s,x): return super().lit(x)
    def possible(s,active,more=()): return super().possible(active,[m for m in more])
def run(count,start):
    T=collections.Counter(); A=collections.Counter(); first=[]
    for seed in range(start,start+count):
        r=random.Random(seed); ex=r.random()<.7; rules=case(r,ex); R=Rules(rules); both=Question(R); ex_=Question(R,'solver'); fast=Question(R,'forward'); S=[x[3] for x in rules]; on={x for x in S if r.random()<.85}; has=any(x[2] for x in rules)
        for q in(r.choice(P),rel(r)):
            w=brute(rules,on,q); both.used=dict(forward=0,solver=0); a=both.ask(q,on); T['questions']+=1; A[w]+=1; T['wrong']+=a!=w; T['proved enough']+=both.used['solver']==0; T['solver alone wrong']+=ex_.ask(q,on)!=w; f=fast.ask(q,on); k='with unless' if has else 'no unless'; T[k]+=1; T[k+': forward alone differs']+=f!=w; T[k+': forward alone falsely certain']+=f in('must','ruled out','contradiction') and f!=w
            if a!=w and len(first)<3: first.append((seed,q,a,w)); print('DIFFERENT',seed,q,a,w,rules,sorted(on))
            if seed%5==0 and not has: T['#66 asked']+=1; T['#66 differs']+=old(rules,on,q)!=w
            if seed%5==0: z=Question(R,'solver',exact=Zx); T['Z3 asked']+=1; T['Z3 differs']+=z.ask(q,on)!=w
            if w=='undecided': T['circles']+=1
            # withdraw one thing and put it back
            x=r.choice(S); o2=on^{x}; b=brute(rules,o2,q); T['flips']+=1; T['flip wrong']+=both.ask(q,o2)!=b; T['back again wrong']+=both.ask(q,on)!=w; T['withdrawing made something certain']+=x in on and w not in('must','ruled out') and b in('must','ruled out')
    return dict(T),dict(A)
class Zx(Z3):
    """Same calls as Exact, so it can stand in for it."""
    def lit(s,x): return Neg(super().lit(x),s.z)
    def __init__(s,R):
        import z3; s.z=z3; s.S=z3.Solver(); s.on=[z3.Bool(f'on{i}') for i in range(len(R.rules))]; L=lambda x:Z3.lit(s,x)
        for (H,Nd,_),a in zip(R.rules,s.on):
            for h in H: s.S.add(z3.Or(z3.Not(a),*[z3.Not(L(n)) for n in Nd],*([] if h==CLASH else [L(h)] if isinstance(h,str) or h[0]!='!=' else [s.v(h[1])-s.v(h[2])!=h[3]])))
    def possible(s,active,more=()): return s.S.check(*[s.on[i] for i in active],*[m.e for m in more])==s.z.sat
    def verdict(s,active,q): l=[s.lit(x) for x in q]; yes=s.possible(active,l); no=any(s.possible(active,[-x]) for x in l); return 'must' if yes and not no else 'ruled out' if no and not yes else 'open' if yes else 'contradiction'
class Neg:
    def __init__(s,e,z): s.e=e; s.z=z
    def __neg__(s): return Neg(s.z.Not(s.e),s.z)
if __name__=='__main__':
    a,b=run(int(sys.argv[1]),int(sys.argv[2]) if sys.argv[2:] else 0); print(json.dumps(a)); print(json.dumps(b)); sys.exit(any(a.get(k,0) for k in('wrong','solver alone wrong','flip wrong','back again wrong','#66 differs','Z3 differs')))
