"""Three ways to answer the same shared form. Each returns whether the goal can be true and whether it can be false."""
import itertools
from shared import Graph,Question,TooBig,Missing,Circular
def groups(Q):
    """Parts of the question that share no unknowns can be answered apart. Returns (the part with the goal, the others)."""
    g=Q.g; parts=[]
    for x in [Q.goal]+Q.told:
        u=g.reach(x); mine=[x]; rest=[]
        for v,xs in parts:
            if v&u: u|=v; mine=xs+mine
            else: rest.append((v,xs))
        parts=rest+[(u,mine)]
    goal=[p for p in parts if Q.goal in p[1]]; main=goal[0] if goal else (0,[Q.goal]); return main,[p for p in parts if p is not main]
# ---- list: every world is one bit ----
def spread(unit,width,total):
    while width<total: unit|=unit<<width; width*=2
    return unit&((1<<total)-1)
def worlds(g,u):
    """Each unknown as {value: the worlds where it has that value}."""
    out={}; stride=1; us=[g.leaves[i] for i in range(u.bit_length()) if u>>i&1]; total=1
    for x in us: total*=len(g.dom[x])
    for x in us:
        d=g.dom[x]; k=len(d); out[x]={v:spread(((1<<stride)-1)<<(j*stride),stride*k,total) for j,v in enumerate(d)}; stride*=k
    return out,total
def size(g,u):
    n=1
    while u: b=u&-u; n*=len(g.dom[g.leaves[b.bit_length()-1]]); u^=b
    return n
def listing(g,u,tops):
    """The worlds where each thing in tops is true."""
    val,total=worlds(g,u); full=(1<<total)-1; B={}
    for i in g.cone(tops):
        op=g.op[i]; ks=g.kids[i]
        if op=='leaf':
            if g.dom[i]==(False,True): B[i]=val[i][True]
        elif op=='const':
            val[i]={g.dom[i][0]:full}; B[i]=full if g.dom[i][0] else 0
        elif op=='and':
            m=full
            for k in ks: m&=B[k]
            B[i]=m
        elif op=='or':
            m=0
            for k in ks: m|=B[k]
            B[i]=m
        elif op=='not': B[i]=full^B[ks[0]]
        elif op=='knows':
            no=full^B[ks[0]]; bad=0; todo=[(full,1)]; seen=[val[k] if k in val else {True:B[k],False:full^B[k]} for k in ks[1:]] # split by what is seen, until a group is settled
            while todo:
                w,j=todo.pop(); n=w&no
                if not n: continue
                if n==w or j>len(seen): bad|=w; continue
                for v in seen[j-1].values():
                    if v&w: todo.append((v&w,j+1))
            B[i]=full^bad
        else:
            vs=[val[k] if k in val else {True:B[k],False:full^B[k]} for k in ks]; out={}
            for c,v in g.tab[i].items():
                m=full
                for x,y in zip(vs,c): m&=x.get(y,0)
                if m: out[v]=out.get(v,0)|m
            if g.dom[i]==(False,True): B[i]=out.get(True,0)
            else: val[i]=out
    return B,full
def by_list(Q,limit=1<<24):
    g=Q.g
    if Q.clash: return False,False
    main,others=groups(Q)
    for u,xs in [main]+others:
        if size(g,u)>limit: raise TooBig('too many worlds to list')
    for u,xs in others:
        B,m=listing(g,u,xs)
        for x in xs: m&=B[x]
        if not m: return False,False
    B,m=listing(g,main[0],main[1])
    for x in main[1]:
        if x!=Q.goal or x in Q.told: m&=B[x]
    return bool(m&B[Q.goal]),bool(m&~B[Q.goal])
# ---- solve: rules become clauses ----
from pysat.solvers import Solver
class Sat:
    """Keeps its clauses and what it learned. A clause only says how a part is worked out, so it stays true whatever is asked next."""
    def __init__(s,g,name='cadical195'): s.g=g; s.name=name; s.S=Solver(name=name); s.var={}; s.n=0; s.know=[]; s.calls=0; s.lessons=0; s.new=[]
    def add(s,c): s.new.append(c)
    def send(s):
        if s.new: s.S.append_formula(s.new); s.new=[]
    def fresh(s): s.n+=1; return s.n
    def lit(s,i,v):
        """The literal that says thing i has value v."""
        d=s.g.dom[i]
        if d==(False,True): return s.var[i] if v else -s.var[i]
        return s.var[i][v]
    def put(s,tops):
        g=s.g
        for i in g.cone([t for t in tops if t not in s.var]):
            if i in s.var: continue
            op=g.op[i]; ks=g.kids[i]; d=g.dom[i]
            if d==(False,True) and op!='not': x=s.var[i]=s.fresh()
            elif op=='not': s.var[i]=-s.var[ks[0]]; continue
            else:
                s.var[i]={v:s.fresh() for v in d}; ls=list(s.var[i].values())
                if op=='const': s.add(ls); continue
                s.add(ls)
                if len(ls)<=6: s.new+=[[-a,-b] for a,b in itertools.combinations(ls,2)]
                else: # at most one value, in a number of clauses that grows with the values and not their square
                    p=None
                    for l in ls[:-1]:
                        q=s.fresh(); s.add([-l,q])
                        if p: s.add([-p,q]); s.add([-p,-l])
                        p=q
                    s.add([-p,-ls[-1]])
            if op=='and':
                for k in ks: s.add([-x,s.var[k]])
                s.add([x]+[-s.var[k] for k in ks])
            elif op=='or':
                for k in ks: s.add([x,-s.var[k]])
                s.add([-x]+[s.var[k] for k in ks])
            elif op=='const': s.add([x] if d[0] else [-x])
            elif op=='table':
                for c,v in g.tab[i].items(): s.add([-s.lit(k,y) for k,y in zip(ks,c)]+[s.lit(i,v)])
            elif op=='knows': s.know.append(i)
    def holds(s,l,m): return (m[abs(l)-1]>0)==(l>0)
    def sees(s,k,m):
        out=[]
        for x in s.g.kids[k][1:]:
            if s.g.dom[x]==(False,True): l=s.var[x]; out.append(l if s.holds(l,m) else -l)
            else: out.append(next(l for l in s.var[x].values() if s.holds(l,m)))
        return out
    def solve(s,want,ks):
        """Is there a world? ks: the knowledge it involves, innermost first. Knowledge starts as a guess. Each wrong guess adds a true clause about who can know what."""
        while True:
            s.calls+=1; s.send()
            if not s.S.solve(assumptions=want): return None
            m=s.S.get_model(); m+=[-i for i in range(len(m)+1,s.n+1)]; ok=True
            for k in ks:
                look=s.sees(k,m); inner=s.g.kids[k][0]; other=s.solve(look+[-s.var[inner]],s.inside(inner)); real=other is None; x=s.var[k]
                if real!=s.holds(x,m):
                    if real: core=set(s.S.get_core() or []) if not s.inside(inner) else set(look); s.add([-l for l in look if l in core]+[x])
                    else: s.add([-l for l in look]+[-x])
                    s.lessons+=1; ok=False; break
            if ok: return m
    def inside(s,x):
        c=s.__dict__.setdefault('_in',{})
        if x not in c: c[x]=[i for i in s.g.cone([x]) if s.g.op[i]=='knows']
        return c[x]
def by_sat(Q,keep=None):
    if Q.clash: return False,False
    s=keep or Sat(Q.g); g=Q.g; s.put(Q.told+[Q.goal]); told=[s.var[x] for x in Q.told]; ks=sorted({k for x in Q.told+[Q.goal] for k in s.inside(x)})
    if g.op[Q.goal]=='const': r=s.solve(told,ks) is not None; v=g.dom[Q.goal][0]; out=(r and v,r and not v)
    else:
        m=s.solve(told,ks)
        if m is None: out=(False,False)
        else: x=s.var[Q.goal]; v=s.holds(x,m); o=s.solve(told+[-x if v else x],ks) is not None; out=(v or o,(not v) or o)
    if keep is None: s.S.delete()
    return out
def verdict(t,f): return 'open' if t and f else 'must' if t else 'ruled out' if f else 'contradiction'
