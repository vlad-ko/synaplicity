"""What stands, what holds so far, and who we are waiting for. Built on #82's engine, which is used as it is.

A record nobody has sent yet, and a record somebody disputes, are the same thing to a conclusion: something that may or may not be so.
'uncertain' writes that down in the engine's own terms, as a statement that rests on its own exception. #82 reports whatever turns on it as undecided."""
import itertools,os,sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../relations']
from relate import Rules,Question,Fast,Exact,relation,ZERO,CLASH,Scaled
def parts(x): return [] if isinstance(x,str) else [x[-3],x[-2]]
def uncertain(rules,maybe=(),statements=(),quantities=(),asks=()):
    """rules: (heads, needs, unless, switch) as the engine keeps them. maybe: indexes of rules that may or may not stand.
    statements, quantities: what someone we haven't fully heard from may still speak about.
    -> (new Rules, {question: the statement to ask instead})"""
    maybe=set(maybe); join={}
    def find(x):
        while join.setdefault(x,x)!=x: join[x]=join[join[x]]; x=join[x]
        return x
    for H,_,_ in rules: # quantities tied together by limits. The zero point doesn't tie: a new limit on one date says nothing about another
        for h in H:
            p=[q for q in parts(h) if q!=ZERO]
            if len(p)==2: join[find(p[0])]=find(p[1])
    touched={find(q) for q in quantities if q!=ZERO}; soft=set(statements); hit=lambda n:any(q!=ZERO and find(q) in touched for q in parts(n)); loose=set(maybe); grow=True
    while grow: # anything that rests on something uncertain
        grow=False
        for i,(H,N,U) in enumerate(rules):
            if i not in loose and (any(n in soft if isinstance(n,str) else hit(n) for n in N) or any(u in soft for u in U)): loose.add(i); grow=True
            if i in loose:
                for h in H:
                    if isinstance(h,str):
                        if h not in soft and h!=CLASH: soft.add(h); grow=True
                    else:
                        for q in parts(h):
                            if q!=ZERO and find(q) not in touched: touched.add(find(q)); grow=True
    R=Rules(); made={}
    def put(H,N,U): R.rules.append((tuple(H),tuple(N),tuple(U))); R.switch.append(None); R.except_|=set(U)
    def undecided(name):
        if name not in made: made[name]=f'maybe: {name}'; put([made[name]],[],[made[name]])
        return made[name]
    def test(n): # a limit someone may still change: known if it already follows, otherwise undecided
        k=('test',n)
        if k not in made: made[k]=f'so far: {n[0]} - {n[1]} <= {n[2]}'; put([made[k]],[n],[]); put([made[k]],[undecided('limit')],[])
        return made[k]
    for s in statements: put([s],[undecided(f'word on {s}')],[])
    for i,(H,N,U) in enumerate(rules):
        N=[test(n) if not isinstance(n,str) and hit(n) else n for n in N]
        if i in loose: H=[h for h in H if isinstance(h,str) and h!=CLASH] # its limits can't be relied on, and its clashes can only rule things out
        if i in maybe: N=N+[undecided(f'rule {i}')]
        if H: put(H,N,U)
    return R,{q:(tuple(test(n) if not isinstance(n,str) and hit(n) else n for n in q)) for q in asks}
def split(q):
    if isinstance(q,tuple) and not isinstance(q[0],str): return [q]
    r=relation(q) if isinstance(q,str) else q
    return [(q,)] if r is None else [((r[1],r[2],r[3]-1),),((r[2],r[1],-r[3]-1),)] if r[0]=='!=' else [tuple(r)]
def settled(rules,q,**k):
    """-> must, ruled out, open, contradiction, or undecided when what is uncertain could change it."""
    asks=split(q)
    if len(asks)==2: # different: either side of equal
        r=relation(q); eq=((r[1],r[2],r[3]),(r[2],r[1],-r[3])); a=settled_parts(rules,eq,**k); return {'must':'ruled out','ruled out':'must'}.get(a,a)
    return settled_parts(rules,asks[0],**k)
def settled_parts(rules,q,**k):
    R,ask=uncertain(rules,asks=[q],**k); E=Question(R); a=E.ask_parts(list(ask[q]),None)
    if a in('open','undecided') and ask[q]!=q: # it may already be impossible, whatever comes
        b=E.ask_parts(list(q),None)
        if b in('ruled out','contradiction'): return b
        return 'undecided'
    return a
class Views:
    """Answers that survive a dispute. trusted: switches nobody disputes."""
    def __init__(s,rules,on=None,limit=2000):
        s.R=rules if isinstance(rules,Rules) else Rules(rules); s.Q=Question(s.R); s.limit=limit; on=[w for w in dict.fromkeys(s.R.switch) if w is not None] if on is None else list(on); s.on=on; S=set(on)
        s.live=[i for i,w in enumerate(s.R.switch) if w is None or w in S]; hard=[i for i in s.live if not s.R.rules[i][2]]; H=Rules(); H.rules=[s.R.rules[i] for i in hard]; H.switch=[s.R.switch[i] for i in hard]; m=H.matter()
        keep=[i for i in range(len(H.rules)) if any(not isinstance(h,str) or h in m for h in H.rules[i][0])]; T=Rules(); T.rules=[H.rules[i] for i in keep]; T.switch=[H.switch[i] for i in keep]; H=T # the rest can't cause a conflict
        s.broken=Question(H).one([i for i,w in enumerate(H.switch) if w is None],[CLASH])=='contradiction' # the undisputed part contradicts itself
        s.conflicts,found=([],[]) if s.broken else Question(H).conflicts(on,tries=5*limit); s.unfinished={w for g in found if isinstance(g,tuple) for w in g[1]}; s.disputed={w for c in s.conflicts for w in c}|s.unfinished; s.rules=[s.R.rules[i] for i in s.live]; s.sw=[s.R.switch[i] for i in s.live]
    def stands(s,q,also=()):
        """Whichever of the disputed records are wrong."""
        if s.broken: return 'contradiction'
        out=s.disputed|set(also); return settled(s.rules,q,maybe=[i for i,w in enumerate(s.sw) if w in out])
    def near(s,q):
        """Disputed records that could bear on this question."""
        want=set(); Q=set(); todo=[x for p in split(q) for x in p]; join={}
        def find(x):
            while join.setdefault(x,x)!=x: x=join[x]
            return x
        for H,_,_ in s.rules:
            for h in H:
                p=[z for z in parts(h) if z!=ZERO]
                if len(p)==2: join[find(p[0])]=find(p[1])
        seen=set(); got=set()
        while todo:
            x=todo.pop(); keys=[x] if isinstance(x,str) else [('q',find(z)) for z in parts(x) if z!=ZERO]
            for k in keys:
                if k in seen: continue
                seen.add(k)
                for i,(H,N,U) in enumerate(s.rules):
                    if any((h==k) if isinstance(h,str) else k in [('q',find(z)) for z in parts(h) if z!=ZERO] for h in H):
                        if s.sw[i] in s.disputed: got.add(s.sw[i])
                        todo+=[*N,*U]
        return got
    def each(s,q):
        """The answer in every coherent view that matters here. None: too many to go through."""
        from pysat.examples.hitman import Hitman
        near=s.near(q); C=[c for c in s.conflicts]; keep=set(near); grow=True
        while grow: # a conflict drags in everyone who is in it
            grow=False
            for c in C:
                if keep&set(c) and not set(c)<=keep: keep|=set(c); grow=True
        if keep&s.unfinished: return None
        C=[c for c in C if set(c)<=keep and keep&set(c)]; rest=s.disputed-keep; out={}; n=0; cost=1+len(s.rules)//100
        with Hitman(bootstrap_with=C,solver='g4',htype='lbx') as H:
            for fix in H.enumerate():
                n+=cost
                if n>s.limit: return None
                on=set(s.on)-set(fix)-rest; a=s.Q.ask(q,on) if isinstance(q,str) else s.Q.ask_parts(list(q),on); out.setdefault(a,[]).append(sorted(fix))
        return out
    def answer(s,q):
        """-> answer, how firmly, and the dispute, which is never dropped."""
        a=s.stands(q); d=dict(question=q,dispute=s.conflicts[:3],disputes=len(s.conflicts))
        if a in('must','ruled out'): return dict(answer=a,grade='stands',**d)
        if s.broken: return dict(answer=None,grade='the undisputed records contradict each other',**d)
        if not s.disputed: return dict(answer=s.Q.ask(q,s.on),grade='no dispute',**d)
        e=s.each(q)
        if e is None: return dict(answer=None,grade='stopped: too many views',**d)
        firm=[k for k in e if k in('must','ruled out')]
        if len(e)==1: return dict(answer=next(iter(e)),grade='stands either way',**d)
        if firm: return dict(answer=None,grade='depends who is right',if_wrong={k:min(v,key=len) for k,v in e.items()},**d)
        return dict(answer='open',grade='stands either way',**d)
class Reader:
    """One party's view of what others have sent. speaks: service -> (statements, quantities) it may ever make claims about."""
    def __init__(s,speaks): s.speaks=speaks; s.heard={}
    def hear(s,e): s.heard.setdefault(e[:2],e) # (service, number, day, id, rule or None, stands). id None: that was everything through that day
    def complete(s,day):
        """Services that have confirmed everything through this day, with nothing missing before it."""
        ok=set()
        for w in s.speaks:
            k=1
            while (w,k) in s.heard:
                e=s.heard[w,k]
                if e[3] is None and e[2]>=day: ok.add(w); break
                k+=1
        return ok
    def standing(s,day):
        last={}
        for (w,n),e in s.heard.items():
            if e[3] is not None and e[2]<=day and n>last.get((w,e[3]),(0,))[0]: last[w,e[3]]=(n,e[4],e[5])
        return [(w,r) for (w,_),(n,r,on) in sorted(last.items()) if on]
    def gather(s,day):
        """Everything heard for this day, each record with a switch of its own, so a dispute can be traced to it."""
        got=s.standing(day); R=Rules(); own=[]
        for k,(w,r) in enumerate(got): n=len(R.rules); R.add(*r,f'{w}: {k}'); own+=[w]*(len(R.rules)-n)
        return Views(R),own
    def sure(s,V,own,q,late):
        """What can be said whatever these services still send, and whoever is wrong in a dispute."""
        return settled(V.R.rules,q,maybe=[i for i,w in enumerate(own) if w in late or V.R.switch[i] in V.disputed],statements=[x for w in late for x in s.speaks[w][0]],quantities=[x for w in late for x in s.speaks[w][1]])
    def answer(s,q,day):
        """-> what follows from what we've heard, whether it is settled, and if not, who to wait for."""
        V,own=s.gather(day); now=V.answer(q); late=sorted(set(s.speaks)-s.complete(day)); now['day']=day; a=now['answer']
        if not late or a is not None and a!='undecided' and s.sure(V,own,q,late)==a: return dict(now,standing='settled')
        wait=list(late)
        if now['grade'] in('stands','no dispute') and a!='undecided':
            for w in late: # the fewest whose word would settle it, if they have nothing to add
                if s.sure(V,own,q,[x for x in late if x not in wait or x==w])==a: wait.remove(w)
        return dict(now,standing='so far',waiting_for=wait)
