"""Ways to answer the same stream. Every method returns the same verdict words and can answer any question at any earlier version.
Solver     one incremental SAT solver, each record behind a switch
Careful    the same solver, but it remembers evidence for its answers: a world that shows 'can be true' or 'can be false', and the records that
           proved an answer impossible. A correction leaves most of those valid, so many questions need no search
Summary    a tree of small decision diagrams that forgets unknowns no live question mentions. Updated in place, stopping as soon as a piece is
           unchanged. Questions it cannot answer go to a Careful solver
Selector   starts with Careful and moves to Summary only when a rule predicts that it will pay (see RULE)"""
import sys,os,time,heapq
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','possibility'))
from case import names; from engine import plan; from satengine import Sat
from pysat.solvers import Solver as PySat; import dd.cudd as cudd
from streams import holds
T=time.perf_counter
class Log:
    """What every method must keep: records, and when each was in force. Rules get an epoch, which changes whenever the rules in force change."""
    def __init__(s,start):
        s.recs=[]; s.at={}; s.on=[]; s.changes=[None]; s.epochs=[0]; s.watch=set()
        for r in start: s.new(r)
    def new(s,r):
        i=s.at[r['id']]=len(s.recs); s.recs.append(r); s.on.append(True)
        if r['kind']=='rule': s.watch|={s.at[x[1:]] for x in r['when'] if x[0]=='@'}|{i}
        return i
    def move(s,ev):
        """Apply a change. Returns the record's index and its new state."""
        if ev[0]=='add': i=s.new(ev[1]); on=True
        else: i=s.at[ev[1]]; on=ev[2]; s.on[i]=on
        s.changes.append((i,on)); s.epochs.append(len(s.changes)-1 if i in s.watch else s.epochs[-1]); return i,on
    @property
    def version(s): return len(s.changes)-1
    def then(s,v):
        """Which records were in force at version v. Undoes later changes, newest first."""
        on=list(s.on); added=set()
        for i,x in reversed(s.changes[v+1:]): on[i]=not x
        return on
    def rules(s,on): return [r for i,r in enumerate(s.recs[:len(on)]) if r['kind']=='rule' and on[i]]
class Enc(Sat):
    """Reuses the reference encoding, with direct clauses where a record is already a clause."""
    def __init__(s,unknowns,name): s.k=0; s.sol=PySat(name); s.T=s.new(); s.sol.add_clause([s.T]); s.u={x:s.new() for x in unknowns}
    def lit(s,x): return s.u[x] if isinstance(x,str) else -s.u[x[1]] if not isinstance(x,bool) and x[0]=='not' and isinstance(x[1],str) else s.f(x)
    def record(s,on,f):
        if not isinstance(f,(str,bool)) and f[0]=='and': [s.record(on,x) for x in f[1:]]
        elif not isinstance(f,(str,bool)) and f[0]=='or': s.sol.add_clause([-on]+[s.lit(x) for x in f[1:]])
        else: s.sol.add_clause([-on,s.lit(f)])
class Solver:
    NAME='m22' # fastest of three on the training streams
    def __init__(s,unknowns,start,log=None):
        s.log=log or Log(start); s.own=log is None; s.e=Enc(unknowns,s.NAME); s.sw=[]; s.sup={}; s.calls=0; s.sync()
    def sync(s): # teach the solver any records it has not seen
        new=s.log.recs[len(s.sw):]
        for r in new:
            v=s.e.new(); s.sw.append(v)
            if r['kind']=='evidence': s.e.record(v,r['says'])
        if any(r['kind']=='rule' for r in new) or not s.sup: s.rules()
    def rules(s): # support is defined by all rules known so far. Switches decide which of them count
        e=s.e; rs=[(i,r) for i,r in enumerate(s.log.recs) if r['kind']=='rule']; s.sup={r['for']:-e.T for _,r in rs}|{x[1:]:-e.T for _,r in rs for x in r['when'] if x[0]=='='}
        for group,cyclic in plan([r for _,r in rs]):
            for _ in range(len(group) if cyclic else 1):
                now=dict(s.sup)
                for c in group: s.sup[c]=e.OR([e.AND([s.sw[i]]+[now[x[1:]] if x[0]=='=' else s.sw[s.log.at[x[1:]]] if x[0]=='@' else -e.u[x[1:]] if x[0]=='!' else e.u[x] for x in r['when']]) for i,r in rs if r['for']==c])
    def change(s,ev): s.log.move(ev); ev[0]=='add' and s.sync()
    def base(s,v):
        on=s.log.on if v is None or v==s.log.version else s.log.then(v); return [x if o else -x for x,o in zip(s.sw,on)]
    def sup_lits(s,sup): return [-s.e.u[x[1:]] if x[0]=='!' else s.e.u[x] for x in sup]
    def ask(s,c,sup,v=None):
        a=s.base(v)+s.sup_lits(sup); s.calls+=2; y=s.e.sol.solve(a+[s.sup[c]]); n=s.e.sol.solve(a+[-s.sup[c]]); return word(y,n)
def word(y,n): return 'possible' if y and n else 'necessary' if y else 'unsupported' if n else 'contradiction'
def true(sup,w): return all(not w[x[1:]] if x[0]=='!' else w[x] for x in sup)
def supported(rules,w,on):
    """Which conclusions have a finite proof in one world. on: records in force, by id."""
    got=set(); go=True
    while go:
        go=False
        for r in rules:
            if r['for'] not in got and all(x[1:] in got if x[0]=='=' else on(x[1:]) if x[0]=='@' else not w[x[1:]] if x[0]=='!' else w[x] for x in r['when']): got.add(r['for']); go=True
    return got
class Careful(Solver):
    KEEP=24
    def __init__(s,*a,**k): s.pool=[]; s.cores={}; s.free=0; super().__init__(*a,**k)
    def fits(s,p): # is a remembered world still allowed? Only records switched on since the last look need checking
        ch=s.log.changes; w,seen,bad=p[0],p[1],p[2]
        for i,on in ch[seen+1:]:
            if on and s.log.recs[i]['kind']=='evidence' and not holds(s.log.recs[i]['says'],w): bad.add(i)
            elif not on: bad.discard(i)
        p[1]=len(ch)-1; return not bad
    def value(s,p,c,sup):
        if not true(sup,p[0]): return None
        ep=s.log.epochs[-1]
        if p[3]!=ep: p[3]=ep; p[4]=supported(s.log.rules(s.log.on),p[0],lambda i:s.log.on[s.log.at[i]])
        return c in p[4]
    def proof(s,key,on,ep): # records that already ruled this out, all still in force under the same rules
        return any(e==ep and all(on[i] for i in core) for core,e in s.cores.get(key,()))
    def ask(s,c,sup,v=None):
        now=v is None or v==s.log.version; found={}; k=tuple(sup)
        if now:
            on,ep=s.log.on,s.log.epochs[-1]
            for p in s.pool:
                if s.fits(p) and (x:=s.value(p,c,sup)) is not None: found[x]=p; 
                if len(found)==2: s.free+=1; return 'possible'
        else: on,ep=s.log.then(v),s.log.epochs[v]
        a=None; out={}
        for side in(True,False):
            if side in found: out[side]=True; continue
            if s.proof((c,k,side),on,ep): out[side]=False; continue
            if a is None: a=[x if o else -x for x,o in zip(s.sw,on)]+s.sup_lits(sup)
            s.calls+=1; r=out[side]=s.e.sol.solve(a+[s.sup[c] if side else -s.sup[c]])
            if r and now: m=s.e.sol.get_model(); s.pool.insert(0,[{u:m[x-1]>0 for u,x in s.e.u.items()},s.log.version,set(),-1,None]); del s.pool[s.KEEP:]
            if not r:
                core=set(s.e.sol.get_core() or ()); l=s.cores.setdefault((c,k,side),[]); l.insert(0,([i for i,x in enumerate(s.sw[:len(on)]) if x in core],ep)); del l[4:]
        if a is None: s.free+=1
        return word(out[True],out[False])
class Brisk(Careful):
    """Careful with a limit on how long it looks through remembered worlds. Added after the first scoring showed a slow tail, and scored on new streams.
    It keeps fewer worlds, moves useful ones to the front, and stops after TRIES that cannot answer."""
    KEEP,TRIES=8,2
    def ask(s,c,sup,v=None):
        if not(v is None or v==s.log.version): return super().ask(c,sup,v)
        found={}; tries=0; front=[]
        for p in list(s.pool):
            if tries>=s.TRIES: break
            x=s.value(p,c,sup) if s.fits(p) else None
            if x is None or x in found: tries+=1; continue
            found[x]=p; front.append(p)
            if len(found)==2: break
        if front: s.pool=front+[p for p in s.pool if not any(p is q for q in front)]
        if len(found)==2: s.free+=1; return 'possible'
        pool,s.pool=s.pool,front # the parent looks only at worlds already known to help
        r=super().ask(c,sup,v); new=[p for p in s.pool if not any(p is q for q in pool)]; s.pool=(new+pool)[:s.KEEP]; return r
class TooWide(Exception): pass
class Summary:
    """Bucket elimination that can be updated. Each unknown has one piece: the records and messages it is the first to be forgotten from.
    A piece joins those, forgets its unknown, and passes the result on. Unknowns that live questions mention are kept instead."""
    LIMIT=18
    def __init__(s,unknowns,start,log=None,ask=None,keep=()):
        s.log=log or Log(start); s.un=unknowns; s.ask_other=ask; s.other=None; s.b=cudd.BDD(memory_estimate=2**30); s.b.configure(reordering=False); s.missed=0; s.work=0
        s.order=eliminate(unknowns,s.log.recs); s.pos={u:i for i,u in enumerate(s.order)}; s.b.declare(*s.order); n=len(s.order) # forgotten first sits on top, so forgetting touches only the top of a diagram
        s.keep=set(); s.facts=[{} for _ in range(n+1)]; s.kids=[{} for _ in range(n+1)]; s.msg=[s.b.true]*(n+1); s.scope=[frozenset()]*(n+1); s.up=[None]*(n+1); s.form={}; s.home={}
        s.hist=[]; s.S={}; s.ep=None; dirty=set()
        for u in keep: s.keep.add(u)
        for i,r in enumerate(s.log.recs):
            if r['kind']=='evidence': dirty.add(s.place(i,s.log.on[i]))
        s.run(dirty|set(range(n))); s.note()
    def f(s,x):
        b=s.b
        if isinstance(x,bool): return b.true if x else b.false
        if isinstance(x,str): return b.var(x)
        op,a=x[0],[s.f(y) for y in x[1:]]
        if op=='not': return ~a[0]
        if op=='implies': return ~a[0]|a[1]
        if op=='iff': return ~b.apply('xor',a[0],a[1])
        if op=='one':
            none,one=b.true,b.false
            for y in a: none,one=none&~y,(one&~y)|(none&y)
            return one
        r=a[0] if a else (b.true if op=='and' else b.false)
        for y in a[1:]: r=r&y if op=='and' else r|y if op=='or' else b.apply('xor',r,y)
        return r
    def forget(s,r,p,memo):
        """Drop unknown p. Only kept unknowns can sit above it, so this rarely goes deeper than one step. The library's own call scans every unknown."""
        b=s.b
        if r==b.true or r==b.false or s.pos[r.var]>p: return r
        h,l=(~r.high,~r.low) if r.negated else (r.high,r.low)
        if s.pos[r.var]==p: return h|l
        k=int(r)
        if k not in memo: memo[k]=b.ite(b.var(r.var),s.forget(h,p,memo),s.forget(l,p,memo))
        return memo[k]
    def place(s,i,on):
        says=s.log.recs[i]['says']; us=names(says)
        if i not in s.form: s.form[i]=(s.f(says),frozenset(us)); s.home[i]=min((s.pos[u] for u in us),default=len(s.order))
        s.facts[s.home[i]][i]=on; return s.home[i]
    def run(s,dirty):
        """Redo changed pieces in forgetting order. A piece whose message did not change stops there."""
        heap=list(dirty); heapq.heapify(heap); done=set(); n=len(s.order); forget=[set()]; 
        while heap:
            p=heapq.heappop(heap)
            if p in done: continue
            done.add(p); s.work+=1; sc=set()
            for i in s.facts[p]: sc|=s.form[i][1]
            for k in s.kids[p]: sc|=s.scope[k]
            if p<n and len(sc)>s.LIMIT or p==n and len(sc)>s.LIMIT+6: raise TooWide(len(sc))
            m=sorted([s.form[i][0] for i,on in s.facts[p].items() if on]+[s.msg[k] for k in s.kids[p]],key=len); r=s.b.true
            u=s.order[p] if p<n else None; drop=u is not None and u not in s.keep
            for x in m: r&=x
            if drop:
                sc.discard(u)
                r=s.forget(r,p,{})
            if p==n: s.msg[n]=r; s.scope[n]=frozenset(sc); continue
            sc=frozenset(sc); to=min((s.pos[x] for x in sc if s.pos[x]>p and x not in s.keep),default=n)
            # a kept unknown still has a piece of its own, but nothing needs to pass through it
            if to==s.up[p] and r==s.msg[p] and sc==s.scope[p]: continue
            if s.up[p] is not None and s.up[p]!=to: s.kids[s.up[p]].pop(p,None); heapq.heappush(heap,s.up[p])
            s.up[p]=to; s.kids[to][p]=1; s.msg[p]=r; s.scope[p]=sc; heapq.heappush(heap,to)
    def support(s):
        if s.ep!=s.log.epochs[-1]:
            b=s.b; s.ep=s.log.epochs[-1]; rs=s.log.rules(s.log.on); S={r['for']:b.false for r in s.log.recs if r['kind']=='rule'}|{x[1:]:b.false for r in rs for x in r['when'] if x[0]=='='}; go=True
            while go:
                go=False
                for r in rs:
                    t=b.true
                    for x in r['when']: t&=S[x[1:]] if x[0]=='=' else (b.true if s.log.on[s.log.at[x[1:]]] else b.false) if x[0]=='@' else ~b.var(x[1:]) if x[0]=='!' else b.var(x)
                    if (y:=S[r['for']]|t)!=S[r['for']]: S[r['for']]=y; go=True
            use={c:set() for c in S}; go=True
            while go:
                go=False
                for r in rs:
                    x=set().union(*[use[y[1:]] if y[0]=='=' else () if y[0]=='@' else (y.lstrip('!'),) for y in r['when']])
                    if not x<=use[r['for']]: use[r['for']]|=x; go=True
            s.S={c:(x,frozenset(use[c])) for c,x in S.items()}
        return s.S
    def note(s): s.hist.append((s.msg[-1],s.support(),frozenset(s.keep)))
    def change(s,ev,moved=None):
        i,on=moved or s.log.move(ev)
        if s.log.recs[i]['kind']=='evidence': s.run({s.place(i,on)})
        s.note()
    def need(s,c,sup,v): S=(s.support() if v is None else s.hist[v][1]); return S[c][1]|{x.lstrip('!') for x in sup}
    def widen(s,us):
        """Remember more unknowns, so new questions can be answered from here on."""
        new=set(us)-s.keep
        if new: s.keep|=new; s.run({s.pos[u] for u in new}|{s.home[i] for i in s.home if s.home[i] in {s.pos[u] for u in new}}); s.hist[-1]=(s.msg[-1],s.support(),frozenset(s.keep))
    def has(s,c,sup,v=None): v=len(s.hist)-1 if v is None else v; return s.hist[v] is not None and s.need(c,sup,v)<=s.hist[v][2]
    def read(s,c,sup,v=None):
        W,S,_=s.hist[-1 if v is None else v]
        for x in sup: W&=~s.b.var(x[1:]) if x[0]=='!' else s.b.var(x)
        f=s.b.false; return word(W&S[c][0]!=f,W&~S[c][0]!=f)
def eliminate(unknowns,recs):
    """Forget the unknown with the fewest neighbours first."""
    nb={u:set() for u in unknowns}
    for r in recs:
        if r['kind']=='evidence':
            x=names(r['says'])
            for u in x: nb[u]|=x-{u}
    h=[(len(v),u) for u,v in nb.items()]; heapq.heapify(h); out=[]
    while h:
        d,u=heapq.heappop(h)
        if u not in nb or d!=len(nb[u]): continue
        S=nb.pop(u); out.append(u)
        for a in S: nb[a]|=S; nb[a]-={a,u}; heapq.heappush(h,(len(nb[a]),a))
    return out
def predict(unknowns,recs):
    """Widest piece and total work, from which unknowns share records. Builds nothing."""
    nb={u:set() for u in unknowns}
    for r in recs:
        if r['kind']=='evidence':
            x=names(r['says'])
            for u in x: nb[u]|=x-{u}
    h=[(len(v),u) for u,v in nb.items()]; heapq.heapify(h); wide=0; work=0.
    while h:
        d,u=heapq.heappop(h)
        if u not in nb or d!=len(nb[u]): continue
        S=nb.pop(u); wide=max(wide,d+1); work+=2.**(d+1)
        for a in S: nb[a]|=S; nb[a]-={a,u}; heapq.heappush(h,(len(nb[a]),a))
    return wide,work
class Always:
    """Summary for everything it can hold, Careful solver for the rest. When a new question makes it too wide, it is rebuilt around recent questions only."""
    RECENT=4
    def __init__(s,unknowns,start,log=None): s.log=log or Log(start); s.un=unknowns; s.sum=None; s.alt=None; s.fail=s.builds=s.missed=s.read=0; s.recent=[]; s.old=[]; s.switch=0.; s.build()
    def build(s):
        t=T(); s.builds+=1
        try:
            s.sum=None; n=Summary(s.un,None,log=s.log); n.hist=[None]*s.log.version+n.hist
            n.widen(set().union(*[n.need(c,k,None) for c,k in s.recent if c in n.support()])) if s.recent else None; s.sum=n
        except TooWide: s.fail+=1
        s.switch+=T()-t
    def solver(s):
        if s.alt is None: s.alt=Careful(s.un,None,log=s.log)
        s.alt.sync(); return s.alt
    def change(s,ev):
        m=s.log.move(ev)
        if s.sum:
            try: s.sum.change(ev,m)
            except TooWide: s.sum=None; s.build()
    def want(s,c,sup): return True
    def ask(s,c,sup,v=None):
        now=v is None or v==s.log.version; q=(c,tuple(sup))
        if now:
            if q in s.recent: s.recent.remove(q)
            s.recent=[q]+s.recent[:s.RECENT-1]
            if s.sum and not s.sum.has(c,sup) and s.want(c,sup):
                try: s.sum.widen(s.sum.need(c,sup,None))
                except TooWide: s.build()
        if s.sum and s.sum.has(c,sup,v): s.read+=1; return s.sum.read(c,sup,v)
        s.missed+=1; return s.solver().ask(c,sup,v)
class Selector(Always):
    """RULE, in plain words:
    1. Start with the Careful solver. It costs almost nothing to set up.
    2. Add up the time it spends searching. Once that passes PAY times the predicted cost of building a summary, consider switching.
       The prediction uses only which unknowns share records. If any piece would be wider than WIDE, never build.
    3. After switching, the summary learns a new question only when it is asked a second time. One-off questions go to the solver.
    4. Compare the summary's cost per event over WINDOW events with the solver's cost per event before the switch. If it is not lower,
       go back, and ask for twice the evidence before trying again."""
    PAY,WIDE,WINDOW=1.0,16,200; PER_UNKNOWN,PER_STATE=30e-6,2e-8
    def __init__(s,unknowns,start,log=None):
        s.log=log or Log(start); s.un=unknowns; s.sum=None; s.alt=None; s.fail=s.builds=s.missed=s.read=s.back=0; s.recent=[]; s.switch=0.; s.pay=s.PAY; s.spent=0.; s.busy=0.; s.events=0; s.look=s.pay*s.PER_UNKNOWN*len(unknowns); s.seen={}; s.mark=None; s.width=None; s.solver()
    def want(s,c,sup): return s.seen.get((c,tuple(sup)),0)>=2
    def tick(s,d):
        s.events+=1; s.busy+=d
        if s.mark and s.events-s.mark[0]>=s.WINDOW:
            if (s.busy-s.mark[1])/(s.events-s.mark[0])>=s.mark[2]: s.sum=None; s.back+=1; s.pay*=2; s.mark=None; s.spent=0.; s.look=s.pay*s.build_cost
            else: s.mark=(s.events,s.busy,s.mark[2])
        elif s.sum is None and s.mark: s.mark=None; s.pay*=2; s.spent=0.; s.look=s.pay*s.build_cost # it outgrew its limit
    def consider(s):
        t=T(); s.width,work=predict(s.un,s.log.recs); s.build_cost=s.PER_UNKNOWN*len(s.un)+s.PER_STATE*work
        if s.width>s.WIDE: s.look=float('inf')
        elif s.spent>=s.pay*s.build_cost:
            rate=s.busy/max(1,s.events); s.build(); s.mark=(s.events,s.busy,rate) if s.sum else None
            if s.sum is None: s.pay*=2; s.look=s.pay*s.build_cost; s.spent=0.
        else: s.look=s.pay*s.build_cost
        s.switch+=T()-t
    def change(s,ev): t=T(); super().change(ev); s.tick(T()-t)
    def ask(s,c,sup,v=None):
        t=T(); q=(c,tuple(sup)); now=v is None or v==s.log.version
        if now: s.seen[q]=s.seen.get(q,0)+1
        k=s.alt.calls; r=super().ask(c,sup,v); d=T()-t
        if s.alt.calls>k and now: s.spent+=d
        s.tick(d)
        if s.sum is None and s.spent>=s.look: s.consider()
        return r
METHODS=dict(solver=Solver,careful=Careful,brisk=Brisk,summary=Always,selector=Selector)
