"""Relations, exceptions and reasons behind one question: what follows from these?

A rule says: if all its needs hold, so do its heads, unless an exception is established. Each rule can have a switch.
Needs, heads and questions are statements (any text) or relations between quantities: 'a <= b + 3', 'a = b', 'a < b', 'a != b', 'a >= 5'.
Every relation is 'x - y <= c', kept as a graph. A contradiction is a loop that adds up to less than nothing.
Quantities are whole numbers in one unit. Nothing here lists their values. The solver is imported only when it is needed."""
import heapq,re
REL=re.compile(r'^\s*([\w\' ]+?)\s*(?:([+-])\s*(\d+))?\s*(<=|>=|!=|=|<|>)\s*(?:(\d+)\s*\*\s*)?([\w\' ]+?)\s*(?:([+-])\s*(\d+))?\s*$')
ZERO='0'; CLASH='clash'
class Scaled(Exception): pass
def relation(t):
    """-> list of (x, y, c) meaning x - y <= c, all of which must hold, or ('!=', x, y, c), or None for a plain statement."""
    if isinstance(t,tuple): return [t]
    m=REL.match(t)
    if not m: return None
    x,s1,n1,op,k,y,s2,n2=m.groups(); a=int(n1 or 0)*(-1 if s1=='-' else 1); b=int(n2 or 0)*(-1 if s2=='-' else 1)
    if re.fullmatch(r'\d+',y): b+=int(y); y=ZERO
    if re.fullmatch(r'\d+',x): a+=int(x); x=ZERO
    c=b-a
    if k and int(k)!=1: raise Scaled(t)
    return {'<=':[(x,y,c)],'<':[(x,y,c-1)],'>=':[(y,x,-c)],'>':[(y,x,-c-1)],'=':[(x,y,c),(y,x,-c)],'!=':('!=',x,y,c)}[op]
opposite=lambda r:(r[1],r[0],-r[2]-1)
class Graph:
    """x - y <= c is an edge from y to x. val is always one assignment that satisfies every edge."""
    def __init__(s): s.out={}; s.val={}; s.log=None
    def undo(s):
        for k,old in reversed(s.log):
            if old is None: s.out[k].pop()
            else: s.val[k]=old
        s.log=None
    def copy(s): g=Graph(); g.out={k:list(v) for k,v in s.out.items()}; g.val=dict(s.val); return g
    def add(s,r,tag=None):
        """-> None, or the tags round a loop that can't be."""
        v,u,w=r; val=s.val; val.setdefault(u,0); val.setdefault(v,0)
        if u==v: return [tag] if w<0 else None
        g=val[u]+w-val[v]
        if g<0:
            new={}; best={v:g}; came={v:(u,tag)}; h=[(g,v)]
            while h:
                d,x=heapq.heappop(h)
                if x in new or d>best[x]: continue
                if x==u:
                    out=[tag]; y=u
                    while y!=v: y,t=came[y]; out.append(t)
                    return out
                new[x]=val[x]+d
                for y,wt,t in s.out.get(x,()):
                    if y in new: continue
                    e=new[x]+wt-val[y]
                    if e<0 and e<best.get(y,0): best[y]=e; came[y]=(x,t); heapq.heappush(h,(e,y))
            if s.log is not None: s.log+=[(x,val[x]) for x in new]
            val.update(new)
        s.out.setdefault(u,[]).append((v,w,tag))
        if s.log is not None: s.log.append((u,None))
        return None
    def tight(s,src,want=None):
        """The smallest c with x - src <= c, for each x it says anything about, and how."""
        if src not in s.val: return {src:0},{}
        val=s.val; best={src:0}; came={}; done={}; h=[(0,src)]; left=set(want) if want is not None else None
        while h:
            d,x=heapq.heappop(h)
            if x in done: continue
            done[x]=d+val[x]-val[src]
            if left is not None:
                left.discard(x)
                if not left: break
            for y,w,t in s.out.get(x,()):
                e=d+w+val[x]-val[y]
                if y not in done and e<best.get(y,float('inf')): best[y]=e; came[y]=(x,t); heapq.heappush(h,(e,y))
        return done,came
    def says(s,r):
        x,y,c=r
        if x==y: return c>=0
        d,_=s.tight(y,[x]); return d.get(x,float('inf'))<=c
class Rules:
    def __init__(s,rules=()):
        """rules: (heads, needs, unless, switch). heads may be one statement or several. switch None: always on."""
        s.rules=[]; s.switch=[]; s.except_=set(); s.n=0; s.scaled=[]
        for r in rules: s.add(*r)
    def part(s,x,heads,needs=(),switch=None): s.rules.append((tuple(heads),tuple(needs),())); s.switch.append(switch)
    def add(s,heads,needs=(),unless=(),switch=None):
        heads=[heads] if isinstance(heads,str) else heads; U=[]; H=[]; N=[[]]
        try:
            for h in heads:
                r=relation(h)
                if r is None: H.append(h)
                elif r[0]=='!=': H.append(r)
                else: H+=r
            for n in needs:
                r=relation(n)
                if r is None: N=[p+[n] for p in N]
                elif r[0]=='!=': _,x,y,c=r; N=[p+[q] for p in N for q in((x,y,c-1),(y,x,-c-1))] # different means either way round
                else: N=[p+r for p in N]
            for u in unless:
                r=relation(u)
                if r is None: U.append(u); continue
                s.n+=1; name=f'exception {s.n}: {u}'; U.append(name)
                for q in([r] if r[0]!='!=' else [[(r[1],r[2],r[3]-1)],[(r[2],r[1],-r[3]-1)]]): s.rules.append(((name,),tuple(q),())); s.switch.append(None)
        except Scaled as e: s.scaled.append((heads,needs,unless,switch,str(e))); return
        for p in N: s.rules.append((tuple(H),tuple(p),tuple(U))); s.switch.append(switch)
        s.except_|=set(U)
    def below(s,x):
        """Every statement this one could rest on, itself included."""
        s.index(); seen={x}; todo=[x]
        while todo:
            for i in s._by.get(todo.pop(),()):
                for n in s.rules[i][1]:
                    if isinstance(n,str) and n not in seen: seen.add(n); todo.append(n)
        return seen
    def index(s):
        if getattr(s,'_n',None)==len(s.rules): return
        s._n=len(s.rules); s._by={}
        for i,(H,_,_) in enumerate(s.rules):
            for h in H:
                if isinstance(h,str): s._by.setdefault(h,[]).append(i)
        s._m=None
    def matter(s):
        """Statements that could lead to a relation, a clash or an exception. The rest have no side effects."""
        s.index()
        if s._m is None:
            m=set(s.except_)|{CLASH}|{n for H,N,_ in s.rules if any(not isinstance(h,str) for h in H) for n in N if isinstance(n,str)}; todo=list(m)
            while todo:
                for i in s._by.get(todo.pop(),()):
                    for n in s.rules[i][1]:
                        if isinstance(n,str) and n not in m: m.add(n); todo.append(n)
            s._m=m
        return s._m
    def groups(s,active):
        """Rules that could ever take part in the same contradiction. Relations only meet around a loop, so a quantity shared by two
        otherwise separate parts, such as the calendar itself, doesn't tie them together."""
        adj={}
        for i in active:
            H,N,_=s.rules[i]
            for z in (*H,*N):
                for v in([('s',z)] if isinstance(z,str) else [('q',z[-3]),('q',z[-2])]): adj.setdefault(('r',i),set()).add(v); adj.setdefault(v,set()).add(('r',i))
        up={}
        def find(x):
            while up.setdefault(x,x)!=x: up[x]=up[up[x]]; x=up[x]
            return x
        num={}; low={}; stack=[]; blocks=0; home={}
        for root in adj:
            if root in num: continue
            num[root]=low[root]=len(num); work=[(root,None,iter(adj[root]))]
            while work:
                v,p,it=work[-1]
                for w in it:
                    if w==p: continue
                    if w in num:
                        if num[w]<num[v]: stack.append((v,w)); low[v]=min(low[v],num[w])
                    else: stack.append((v,w)); num[w]=low[w]=len(num); work.append((w,v,iter(adj[w]))); break
                else:
                    work.pop()
                    if work:
                        u=work[-1][0]; low[u]=min(low[u],low[v])
                        if low[v]>=num[u]:
                            b=('b',blocks); blocks+=1
                            while True:
                                e=stack.pop()
                                for x in e:
                                    if x[0]=='q': continue
                                    if x in home: up[find(home[x])]=find(b) # a statement or a rule in two parts ties them
                                    else: home[x]=b
                                if e==(u,v): break
        out={}
        for i in active: out.setdefault(find(home[('r',i)]) if ('r',i) in home else ('alone',i),[]).append(i)
        return list(out.values())
class Fast:
    """Works forward: reasons that are met, and the tightest limits between quantities. Then looks for one world where nothing else is true."""
    name='forward'
    def __init__(s,R,active,extra=()):
        s.R=R; s.active=active; s.S=set(); s.G=Graph(); s.bad=None; s.differ=[]; s.why={}; rules=[R.rules[i] for i in active]+[((e,) if not isinstance(e,list) else tuple(e),(),()) for e in extra]; s.rules=rules
        s.tags=[*active,*[-1]*len(extra)]; need={}; wait={}; tests={}; todo=[]; fired=set()
        def fire(k):
            if k in fired: return
            fired.add(k)
            for h in rules[k][0]:
                if isinstance(h,str):
                    if h==CLASH and s.bad is None: s.bad=[k]
                    if h not in s.S: s.S.add(h); s.why[h]=k; todo.append(h)
                elif h[0]=='!=': s.differ.append((h[1:],k))
                else:
                    z=s.G.add(h,k)
                    if z is not None and s.bad is None: s.bad=z
                    s.moved=True
        s.moved=False; left={}
        for k,(H,N,_) in enumerate(rules):
            m=0
            for n in N:
                if isinstance(n,str): wait.setdefault(n,[]).append(k); m+=1
                elif n[0]==n[1] and n[2]>=0: continue
                else: tests.setdefault(n,[]).append(k); m+=1
            left[k]=m
        for k,m in left.items():
            if not m: fire(k)
        while s.bad is None:
            while todo:
                for k in wait.get(todo.pop(),()):
                    left[k]-=1
                    if not left[k]: fire(k)
            if s.bad is not None or not s.moved or not tests: break
            s.moved=False; by={}
            for n in tests: by.setdefault(n[1],[]).append(n)
            for y,T in by.items():
                d,_=s.G.tight(y,[t[0] for t in T])
                for t in T:
                    if d.get(t[0],float('inf'))<=t[2]:
                        for k in tests.pop(t):
                            left[k]-=1
                            if not left[k]: fire(k)
            if not todo and not s.moved: break
        for (x,y,c),k in s.differ: # 'a != b' with a = b already forced
            if s.bad is None and s.G.says((x,y,c)) and s.G.says((y,x,-c)): s.bad=[k]
        s.left=left; s.fired=fired; s.ready=None; s.tried=False; s.world=None
    def finish(s):
        """Rules that haven't fired. Those that could only make harmless statements true are set aside."""
        if s.ready is None:
            s.ready=[]; s.idle={}; m=s.R.matter()
            for k,(H,N,_) in enumerate(s.rules):
                if k in s.fired: continue
                r=(H,[n for n in N if isinstance(n,str) and n not in s.S],[n for n in N if not isinstance(n,str)])
                if any(not isinstance(h,str) or h in m for h in H): s.ready.append(r)
                else:
                    for h in H: s.idle.setdefault(h,[]).append(r)
    def repair(s,G,also,never,more=(),rounds=80):
        """Move the quantities until every rule holds. A condition that comes true is made false if possible, and otherwise its rule fires."""
        val=G.val; get=val.get; rules=s.ready+list(more); differ=[d for d,_ in s.differ]; done=set()
        for _ in range(rounds):
            ok=True
            for k,(H,W,N) in enumerate(rules):
                if k in done: continue
                for w in W:
                    if w not in also: break
                else:
                    for x,y,c in N:
                        if get(x,0)-get(y,0)>c: break
                    else:
                        ok=False
                        for n in N:
                            if G.add(opposite(n)) is None: break
                        else:
                            done.add(k)
                            for h in H:
                                if isinstance(h,str):
                                    if h==CLASH or h in never: return False
                                    also.add(h)
                                elif h[0]=='!=': differ.append(h[1:])
                                elif G.add(h) is not None: return False
            for x,y,c in differ:
                if get(x,0)-get(y,0)==c:
                    ok=False
                    if G.add((x,y,c-1)) is not None and G.add((y,x,-c-1)) is not None: return False
            if ok: return True
        return False
    def witness(s):
        """One world where every rule holds and no exception is true beyond those established. None: can't show one, so cases may matter."""
        if s.bad is not None: return None
        if not s.tried:
            s.finish(); s.tried=True; G=s.G.copy(); also=set()
            if s.repair(G,also,s.R.except_-s.S): s.world=G; s.also=also
        return s.world.val if s.world else None
    def find(s,parts=(),never=(),more=()):
        """Is there also a world where these relations hold and these statements don't? True, or None when it can't be shown."""
        if s.witness() is None: return None
        for G,also in((s.world,s.also),(s.G,())):
            if any(x in also for x in never): continue
            if not more and G is s.world and all(G.val.get(x,0)-G.val.get(y,0)<=c for x,y,c in parts): return True
            G.log=[]; good=all(G.add(p) is None for p in parts) and s.repair(G,set(also),set(never),more); G.undo()
            if good: return True
        return None
    def without(s,x): return None if x in s.S else s.find(never=(x,),more=[] if x in s.R.matter() else [t for h in s.R.below(x) for t in s.idle.get(h,())]) if s.witness() is not None else None
    def other(s,parts): return s.find(parts)
class Exact:
    """Every possibility, without listing any. A yes/no solver guesses, the graph checks, and each impossible loop becomes a rule it must respect."""
    name='solver'
    def __init__(s,R):
        from pysat.solvers import Solver
        s.S=Solver('cadical195'); s.v={}; s.rel={}; s.R=R; s.on=[]; s.loops=0
        for H,N,_ in R.rules: a=s.new(); s.on.append(a); s.clause(H,N,-a)
    def new(s): s.v[len(s.v)]=None; return len(s.v)
    def lit(s,x):
        if isinstance(x,str):
            if x not in s.v: s.v[x]=len(s.v)+1
            return s.v[x]
        o=opposite(x)
        if o in s.v: return -s.v[o]
        if x not in s.v: s.v[x]=len(s.v)+1; s.rel[s.v[x]]=x
        return s.v[x]
    def clause(s,H,N,guard):
        base=[guard]+[-s.lit(n) for n in N]
        for h in H:
            if h==CLASH: s.S.add_clause(base)
            elif h[0]=='!=' and not isinstance(h,str): _,x,y,c=h; s.S.add_clause(base+[s.lit((x,y,c-1)),s.lit((y,x,-c-1))])
            else: s.S.add_clause(base+[s.lit(h)])
    def possible(s,active,more=()):
        A=[s.on[i] for i in active]+list(more)
        while s.S.solve(assumptions=A):
            G=Graph(); m=s.S.get_model(); bad=None
            for v,r in s.rel.items():
                t=v<=len(m) and m[v-1]>0; bad=G.add(r if t else opposite(r),v if t else -v)
                if bad is not None: break
            if bad is None: return True
            s.S.add_clause([-x for x in set(bad)]); s.loops+=1
        return False
    def verdict(s,active,q):
        """q: list of parts that must all hold."""
        l=[s.lit(x) for x in q]; yes=s.possible(active,l); no=any(s.possible(active,[-x]) for x in l); return 'must' if yes and not no else 'ruled out' if no and not yes else 'open' if yes else 'contradiction'
class Question:
    """The one interface. engine: 'both' tries forward first and hands over only when it can't show that was enough."""
    def __init__(s,R,engine='both',exact=None):
        s.R=R; s.engine=engine; s.ex=None; s.make=exact or Exact; s.used={'forward':0,'solver':0}; s.kept={}; s.needed={n for _,N,_ in R.rules for n in N if isinstance(n,str)}
    def solver(s):
        if s.ex is None: s.ex=s.make(s.R)
        return s.ex
    def fast(s,active):
        k=tuple(active)
        if k not in s.kept:
            if len(s.kept)>7: s.kept.pop(next(iter(s.kept)))
            s.kept[k]=Fast(s.R,active)
        return s.kept[k]
    def established(s,active):
        """Which exceptions follow. 'all' when the evidence contradicts itself."""
        if s.engine!='solver':
            F=s.fast(active)
            if F.bad is not None: return 'all'
            if s.engine=='forward' or F.witness() is not None: s.used['forward']+=1; return F.S&s.R.except_
        s.used['solver']+=1; X=s.solver()
        if not X.possible(active): return 'all'
        return {e for e in s.R.except_ if not X.possible(active,[-X.lit(e)])}
    def applies(s,on):
        """-> (rules that apply for certain, rules that might). They differ only when exceptions argue in a circle."""
        on=None if on is None else set(on); base=[i for i,w in enumerate(s.R.switch) if w is None or on is None or w in on]
        if not s.R.except_: return base,base
        E=s.R.except_; pick=lambda U:[i for i in base if U!='all' and not any(u in U for u in s.R.rules[i][2]) or not s.R.rules[i][2]]; hi='all'
        while True:
            L=s.established(pick(hi)); H=s.established(pick(L))
            if H==hi: return pick(hi),pick(L)
            hi=H
    def one(s,active,q):
        if s.engine!='solver':
            F=s.fast(active)
            if F.bad is not None: return 'contradiction'
            lack=[x for x in q if not(x in F.S if isinstance(x,str) else F.G.says(x))]
            if not lack:
                if s.engine=='forward' or F.witness() is not None: s.used['forward']+=1; return 'must'
            elif s.engine=='forward': s.used['forward']+=1; return 'ruled out' if Fast(s.R,active,extra=[list(q)]).bad is not None else 'open'
            elif F.witness() is not None:
                rel=[x for x in lack if not isinstance(x,str)]; words=[x for x in lack if isinstance(x,str)]
                no=any(F.without(x) for x in words) or any(F.other([opposite(x)]) for x in rel) # a world without it
                if no and not any(x in s.needed for x in words) and (not rel or F.other(rel)): s.used['forward']+=1; return 'open'
                if no:
                    P=Fast(s.R,active,extra=[list(q)])
                    if P.bad is not None: s.used['forward']+=1; return 'ruled out'
                    if P.witness() is not None: s.used['forward']+=1; return 'open'
        s.used['solver']+=1; return s.solver().verdict(active,q)
    def ask(s,question,on=None):
        """-> must, ruled out, open, contradiction, or undecided when it turns on exceptions that depend on each other."""
        if any(w is None or on is None or w in on for *_,w,_ in s.R.scaled): return 'beyond this engine'
        try: q=relation(question)
        except Scaled: return 'beyond this engine'
        q=[question] if q is None else q
        if q[0]=='!=': a=s.ask_parts([(q[1],q[2],q[3]),(q[2],q[1],-q[3])],on); return {'must':'ruled out','ruled out':'must'}.get(a,a)
        return s.ask_parts(q,on)
    def ask_parts(s,q,on):
        low,up=s.applies(on); a=s.one(low,q)
        if low==up or a in('must','ruled out','contradiction'): return a
        return a if s.one(up,q)==a else 'undecided'
    def conflicts(s,on,most=1000,smallest=False,tries=None):
        """Groups of switches that can't all be right, smallest first. Exceptions are settled once, with everything on."""
        from pysat.examples.hitman import Hitman
        on=list(on); active,_=s.applies(on); out=[]; fixes=[]
        for g in s.R.groups(active):
            F=Fast(s.R,g)
            if F.bad is None and (s.engine!='solver' and F.witness() is not None or s.solver().possible(g)): continue
            by={}; free=[i for i in g if s.R.switch[i] is None]
            for i in g: by.setdefault(s.R.switch[i],[]).append(i)
            mine=[w for w in on if w in by]; left=tries
            def bad(c):
                nonlocal left
                A=[*free,*[i for w in c for i in by[w]]]; F=Fast(s.R,A)
                if left is not None: left-=1+len(A)//20
                if F.bad is not None: return True
                return False if F.witness() is not None else not s.solver().possible(A)
            got=[]; lacks=[]
            with Hitman(solver='g4',htype='sorted') as H:
                pick=[]
                while len(got)<most:
                    if left is not None:
                        if left<0: lacks=('stopped',mine); break # the caller asked for a limit, and this tangle is past it
                    if bad(pick):
                        got.append(sorted(pick)); H.block(pick)
                        if smallest: break
                    else:
                        keep=list(pick); rest=[w for w in mine if w not in pick]; step=max(1,len(rest)//2)
                        while rest:
                            t=rest[:step]
                            if not bad([*keep,*t]): keep+=t; rest=rest[step:]
                            elif step==1: rest=rest[1:]
                            else: step=max(1,step//2)
                        k=set(keep); lack=[w for w in mine if w not in k]; lacks.append(sorted(lack)); H.hit(lack)
                    pick=H.get()
                    if pick is None: break
            out+=got; fixes.append(lacks)
        out=sorted({tuple(x) for x in out},key=lambda x:(len(x),x)); return [list(x) for x in out][:1 if smallest else None],fixes
def limits(R,active,public):
    """Everything a set of relations says about the public quantities, as the tightest limit for each pair. Private ones are forgotten exactly."""
    F=Fast(R,active)
    if F.bad is not None: return None
    out=[]
    for y in public:
        d,_=F.G.tight(y)
        out+=[(x,y,d[x]) for x in public if x!=y and x in d]
    return out
