"""What stands, what holds so far, and who we are waiting for. Built on #82's engine, whose reasoning is unchanged.

A record nobody has sent yet, and a record somebody disputes, are the same thing to a conclusion: something that may or may not be so.
'settled' asks what can be said either way. Every question is asked only of the part of the evidence connected to it, so trouble elsewhere stays there."""
import os,sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../relations']
from relate import Rules,Question,Fast,relation,ZERO,CLASH
def parts(x): return [] if isinstance(x,str) else [q for q in x[-3:-1] if q!=ZERO]
def split(q):
    """-> the parts that must all hold, and whether the question was 'not equal'."""
    if isinstance(q,tuple) and not isinstance(q[0],str): return q,False
    r=relation(q) if isinstance(q,str) else q
    return ((q,),False) if r is None else (((r[1],r[2],r[3]),(r[2],r[1],-r[3])),True) if r[0]=='!=' else (tuple(r),False)
FLIP={'must':'ruled out','ruled out':'must'}
class Ties:
    """Which statements and quantities hang together. Late: for each party still to be heard, (statements, quantities, what it reads, whether it may say that things can't be so)."""
    def __init__(s,rules,late=()):
        s.rules=rules; s.late=list(late); s.up={}; s.Q={}
        for H,_,_ in rules: # limits tie quantities. The zero point doesn't: a limit on one date says nothing about another
            for h in H:
                p=parts(h)
                if len(p)==2: s.Q[s.find(s.Q,p[0])]=s.find(s.Q,p[1])
        for i,(H,N,U) in enumerate(rules):
            for x in (*H,*N,*U):
                for k in s.keys(x): s.up[s.find(s.up,k)]=s.find(s.up,('rule',i))
        for j,(S,Z,W,_) in enumerate(s.late):
            for x in (*S,*[('q',s.find(s.Q,z)) for z in Z],*[k for w in W for k in (w,('q',s.find(s.Q,w)))]): s.up[s.find(s.up,x)]=s.find(s.up,('late',j))
    @staticmethod
    def find(up,x):
        while up.setdefault(x,x)!=x: up[x]=up[up[x]]; x=up[x]
        return x
    def keys(s,x): return [] if x==CLASH else [x] if isinstance(x,str) else [('q',s.find(s.Q,z)) for z in parts(x)]
    def about(s,q):
        """-> the rules and the late parties connected to this question."""
        mine={s.find(s.up,k) for x in q for k in s.keys(x)}; return [i for i in range(len(s.rules)) if s.find(s.up,('rule',i)) in mine],[j for j in range(len(s.late)) if s.find(s.up,('late',j)) in mine]
def settled(rules,q,maybe=(),late=()):
    """What can be said whatever the 'maybe' rules turn out to be and whatever the late parties still send.
    -> must, ruled out, open, contradiction, or undecided when it could go either way."""
    q,flip=split(q); T=Ties(rules,late); keep,who=T.about(q); maybe=set(maybe); maybe={n for n,i in enumerate(keep) if i in maybe}; a=_settled([rules[i] for i in keep],q,maybe,[late[j] for j in who]); return FLIP.get(a,a) if flip else a
def _settled(rules,q,maybe,late):
    T=Ties(rules,late); touched={('q',T.find(T.Q,z)) for _,Z,_,_ in late for z in Z}; soft={x for S,*_ in late for x in S}; loose=set(maybe); grow=True
    hit=lambda n:not isinstance(n,str) and any(k in touched for k in T.keys(n))
    while grow: # whatever rests on something uncertain is uncertain
        grow=False
        for i,(H,N,U) in enumerate(rules):
            if i not in loose and (any(hit(n) or n in soft for n in N) or any(u in soft for u in U)): loose.add(i); grow=True
            if i in loose:
                for h in H:
                    for k in T.keys(h):
                        if k not in (soft if isinstance(h,str) else touched): (soft if isinstance(h,str) else touched).add(k); grow=True
    # the widest view: anything uncertain may be true. Uncertain limits and clashes are left out, since they can only take possibilities away
    R=Rules(); made={}; at={}
    def put(H,N,U): R.rules.append((tuple(H),tuple(N),tuple(U))); R.switch.append(None); R.except_|=set(U); return len(R.rules)-1
    def unknown(name):
        if name not in made: made[name]='maybe: '+name; put([made[name]],[],[made[name]])
        return made[name]
    def test(n):
        if not hit(n): return n
        if n not in made: made[n]=f'so far: {n[0]} - {n[1]} <= {n[2]}'; put([made[n]],[n],[]); put([made[n]],[unknown('limit')],[])
        return made[n]
    for S,*_ in late:
        for x in S: put([x],[unknown('word on '+x)],[])
    for i,(H,N,U) in enumerate(rules): at[i]=put([h for h in H if isinstance(h,str) and h!=CLASH] if i in loose else H,[test(n) for n in N]+([unknown(f'rule {i}')] if i in maybe else []),U)
    asked=[test(x) for x in q]; E=Question(R); low,up=E.applies(None); low=set(low); may=Fast(R,range(len(R.rules))).S # every default at once, as #82 first tries them
    hard=lambda i:any(h==CLASH or not isinstance(h,str) for h in rules[i][0]); risks={i for i in loose if hard(i) and all(not isinstance(n,str) or n in may for n in R.rules[at[i]][1])} # could bring in a limit or a clash
    use={}
    for i,(H,N,U) in enumerate(rules):
        for n in (*N,*U):
            for k in T.keys(n): use.setdefault(k,[]).append(i)
    reads={}
    for j,(S,Z,W,no) in enumerate(late):
        for w in [*W,*(S if no else ())]: [reads.setdefault(k,[]).append(j) for k in (w,('q',T.find(T.Q,w)))] # a name may be a statement or a quantity
    def leads(start):
        """Could the consequences of these run into a limit or a clash we can't be sure of?"""
        seen=set(); todo=list(start)
        while todo:
            k=todo.pop()
            if k in seen: continue
            seen.add(k)
            for i in use.get(k,()):
                if i in loose and hard(i): return True
                todo+=[y for h in rules[i][0] for y in T.keys(h)]
            for j in reads.get(k,()):
                if late[j][1] or late[j][3]: return True
                todo+=late[j][0]
        return False
    if late: # settled also means nobody still to be heard could draw what it rests on into a dispute
        rest={k for x in q for k in T.keys(x)}; todo=list(rest); made_by={}
        for i,(H,N,U) in enumerate(rules):
            for h in H:
                for k in T.keys(h): made_by.setdefault(k,[]).append(i)
        while todo:
            for i in made_by.get(todo.pop(),()):
                for k in [k for n in (*rules[i][1],*rules[i][2]) for k in T.keys(n)]:
                    if k not in rest: rest.add(k); todo.append(k)
        if leads(rest): return 'undecided'
    # defaults that collide leave everything connected to them undecided, so if that could still happen, lean on no default
    collide=any(U and (i in risks or leads(k for h in H for k in T.keys(h))) for i,(H,N,U) in enumerate(rules)) or any(Z or no or leads(S) for S,Z,W,no in late)
    sure=Rules(); sure.rules=[(H,N,()) for i,(H,N,U) in enumerate(rules) if i not in maybe and at[i] in low and not(U and collide)]; sure.switch=[None]*len(sure.rules)
    a=Question(sure).one(list(range(len(sure.rules))),list(q))
    if a!='open': return a
    return 'open' if not collide and not leads(k for x in q for k in T.keys(x)) and E.one(up,asked)=='open' else 'undecided'
class Views:
    """Answers that survive a dispute. A switch of None means nobody disputes it."""
    def __init__(s,rules,limit=2000):
        if not isinstance(rules,Rules): R=Rules(); [R.add(*r) for r in rules]; rules=R
        s.R=rules; s.limit=limit; s.Q=Question(rules); s.on=[w for w in dict.fromkeys(rules.switch) if w is not None]; s.ties=Ties(rules.rules); s.kept={}
        hard=[i for i,r in enumerate(rules.rules) if not r[2]]; H=Rules(); H.rules=[rules.rules[i] for i in hard]; H.switch=[rules.switch[i] for i in hard]; m=H.matter(); keep=[i for i,r in enumerate(H.rules) if any(not isinstance(h,str) or h in m for h in r[0])]; H2=Rules(); H2.rules=[H.rules[i] for i in keep]; H2.switch=[H.switch[i] for i in keep] # the rest can't cause a conflict
        s.broken=Question(H2).one([i for i,w in enumerate(H2.switch) if w is None],[CLASH])=='contradiction'; s.conflicts,found=([],[]) if s.broken else Question(H2).conflicts(s.on,tries=5*limit); s.unfinished={w for g in found if isinstance(g,tuple) for w in g[1]}; s.disputed={w for c in s.conflicts for w in c}|s.unfinished
    def about(s,q):
        """The same, for the part of the evidence connected to this question."""
        keep,_=s.ties.about(split(q)[0]); k=tuple(keep)
        if len(keep)==len(s.R.rules): return s
        if k not in s.kept: R=Rules(); R.rules=[s.R.rules[i] for i in keep]; R.switch=[s.R.switch[i] for i in keep]; R.except_={u for r in R.rules for u in r[2]}; s.kept[k]=Views(R,s.limit)
        return s.kept[k]
    def ask(s,q,on): q,flip=split(q); a=s.Q.ask_parts(list(q),on); return FLIP.get(a,a) if flip else a
    def stands(s,q): return settled(s.R.rules,q,maybe=[i for i,w in enumerate(s.R.switch) if w in s.disputed])
    def each(s,q):
        """The answer in every coherent view. None: too many to go through."""
        from pysat.examples.hitman import Hitman
        if s.unfinished: return None
        out={}; n=0; cost=1+len(s.R.rules)//100
        with Hitman(bootstrap_with=s.conflicts,solver='g4',htype='lbx') as H:
            for fix in H.enumerate():
                n+=cost
                if n>s.limit: return None
                out.setdefault(s.ask(q,set(s.on)-set(fix)),[]).append(sorted(fix))
        return out
    def answer(s,q):
        """-> answer, how firmly, and any dispute it is connected to, which is never dropped."""
        V=s.about(q); d=dict(question=q,dispute=V.conflicts[:3],disputes=len(V.conflicts),disputes_elsewhere=len(s.conflicts)-len(V.conflicts))
        if V.broken: return dict(answer=None,grade='the undisputed records contradict each other',**d)
        if not V.disputed: return dict(answer=V.ask(q,V.on),grade='no dispute',**d)
        a=V.stands(q)
        if a in('must','ruled out'): return dict(answer=a,grade='stands',**d)
        e=V.each(q)
        if e is None: return dict(answer=None,grade='stopped: too many views',**d)
        if len(e)==1: return dict(answer=next(iter(e)),grade='stands either way',**d)
        return dict(answer=None,grade='depends who is right',if_wrong={k:min(v,key=len) for k,v in e.items()},**d)
class Reader:
    """One party's view of what others have sent. speaks: service -> what it may ever do: (statements it supports, quantities it limits, what it reads, whether it may say that things can't be so)."""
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
        R=Rules(); own=[]
        for k,(w,r) in enumerate(s.standing(day)): n=len(R.rules); R.add(*r,f'{w}: {k}'); own+=[w]*(len(R.rules)-n)
        return Views(R),own
    def sure(s,V,own,q,late):
        """What can be said whatever these services still send, and whoever is wrong in a dispute."""
        return settled(V.R.rules,q,maybe=[i for i,w in enumerate(own) if w in late or V.R.switch[i] in V.disputed],late=[s.speaks[w] for w in late])
    def answer(s,q,day):
        """-> what follows from what we've heard, whether it is settled, and if not, who to wait for."""
        V,own=s.gather(day); now=V.answer(q); late=sorted(set(s.speaks)-s.complete(day)); now['day']=day; a=now['answer']
        if not late or a is not None and a!='undecided' and s.sure(V,own,q,late)==a: return dict(now,standing='settled')
        wait=list(late)
        if now['grade'] in('stands','no dispute') and a!='undecided':
            for w in late: # the fewest whose word would settle it, if they have nothing to add
                if s.sure(V,own,q,[x for x in late if x not in wait or x==w])==a: wait.remove(w)
        return dict(now,standing='so far',waiting_for=wait)
