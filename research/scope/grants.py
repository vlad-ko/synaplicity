"""Who may say what. A grant is a record like any other: somebody made it, on a day, and it can be disputed or withdrawn.

shape      (act, about, given, reads)
           act     'say' a statement, 'limit' a pair of quantities, 'forbid' things together
           about   the statement, or the pair of quantities ('0' for a plain number), or None for 'forbid'
           given   what each such record must rest on. For 'forbid', the things that can't all be so
           reads   what else it may mention
event      (service, number, day, id, body, stands)
           body    ('rule', (heads, needs, unless)) or ('grant', holder, shape, may pass it on, first day, last day)
                   or ('end', grant id, from day), which withdraws authority from that day on. Day 0 means it was never valid
                   or None: that was everything through this day"""
from local import Net,norm,steady,answer,split,parts,FLIP,relation,ZERO,CLASH,opposite
ROOT_ACT='anything'
def names(x):
    r=relation(x) if isinstance(x,str) else [x]
    return {x} if r is None else set(r[1:3])-{ZERO} if r[0]=='!=' else {z for t in r for z in t[:2]}-{ZERO}
def shape(act,about=None,given=(),reads=()): return (act,frozenset(about) if act=='limit' else about,frozenset(given),frozenset(reads))
def heads_of(rule):
    """-> the act and subject of each thing a record does."""
    out=[]
    for h in rule[0]:
        r=relation(h)
        if h==CLASH: out.append(('forbid',None))
        elif r is None: out.append(('say',h))
        else: out.append(('limit',frozenset((r[1],r[2]) if r[0]=='!=' else r[0][:2])))
    return out
def fits(sh,rule):
    """Is this record inside this authority?"""
    act,about,given,reads=sh
    if act==ROOT_ACT: return True
    if any(x!=(act,about) for x in heads_of(rule)): return False
    if act=='forbid' and not rule[1]: return False # 'nothing can be so' is nobody's to say
    used=[*rule[1],*rule[2]]; return given<=set(rule[1]) and all(n in given or n in reads or names(n)<=reads for n in used)
def within(a,b):
    """Is authority a no wider than authority b?"""
    if b[0]==ROOT_ACT: return True
    return a[:2]==b[:2] and b[2]<=a[2] and all(x in b[2]|b[3] or names(x)<=b[3] for x in a[2]|a[3])
def least(rules):
    """The one least authority that covers a job: exactly what each record does, minus anything another part already covers."""
    S=list(dict.fromkeys((act,about,frozenset(N),frozenset(U)) for H,N,U in rules for act,about in heads_of((H,N,U)))); return [a for i,a in enumerate(S) if not any(j!=i and within(a,b) and (not within(b,a) or j<i) for j,b in enumerate(S))]
class Desk:
    """One reader's view: what it heard, from whom, and under what authority. roots: services that need no grant."""
    def __init__(s,roots,services,enforce=True): s.roots=set(roots); s.services=set(services)|s.roots; s.heard={}; s.enforce=enforce
    def hear(s,e): s.heard.setdefault(e[:2],e)
    def complete(s,day):
        ok=set()
        for w in s.services:
            k=1
            while (w,k) in s.heard:
                e=s.heard[w,k]
                if e[4] is None and e[2]>=day: ok.add(w); break
                k+=1
        return ok
    def standing(s,day):
        last={}
        for (w,n),e in s.heard.items():
            if e[4] is not None and e[2]<=day and n>last.get((w,e[3]),(0,))[0]: last[w,e[3]]=(n,e[2],e[4],e[5])
        return {k:(d,b) for k,(n,d,b,on) in sorted(last.items(),key=str) if on}
    def book(s,day):
        """Everything on record by this day: grants, endings, and ordinary records."""
        st=s.standing(day); G={k:b[1:] for k,(d,b) in st.items() if b[0]=='grant'}; A={k:b[1:] for k,(d,b) in st.items() if b[0]=='end'}; return G,A,{k:(d,b[1]) for k,(d,b) in st.items() if b[0]=='rule'}
    def over(s,G):
        """For each grant, the grants it could rest on."""
        M={}
        for p,g in G.items():
            if g[2]: M.setdefault(g[0],[]).append(p)
        return {k:None if k[0] in s.roots else [p for p in M.get(k[0],()) if p!=k and within(g[1],G[p][1])] for k,g in G.items()}
    def authority(s,day,known=None,late=()):
        """The rules that say which grants hold on a day, going by what was on record by 'known'. Ordinary rules, so loops can't hold themselves up.
        -> rules, switches, and for each rule the late service it turns on, if any."""
        known=day if known is None else known; G,A,_=s.book(known); up=s.over(G); R=[]; W=[]; L=[]; ends={}
        for (w,_),(g,f) in A.items(): ends.setdefault(g,[]).append((w,f))
        def above(k,seen=()): return {k[0]}|{w for p in up[k] or () if p not in seen for w in above(p,(*seen,k))}
        for k,(holder,sh,more,a,b) in G.items():
            if not a<=day<=b or any(f<=day and w in above(k) for w,f in ends.get(k,())): continue # ended by whoever gave it, or by someone above them
            for p in ([None] if up[k] is None else up[k]): R.append(((('holds',k).__str__(),),(() if p is None else (('holds',p).__str__(),)),())); W.append(f'{k[0]}: {k[1]}'); L.append(k[0] if k[0] in late else None)
        return R,W,L
    def valid(s,day,known=None):
        """Every grant that holds on a day, as far as was known by another."""
        R,W,_=s.authority(day,known); got=set(); grow=True
        while grow:
            grow=False
            for (h,),n,_ in R:
                if h not in got and all(x in got for x in n): got.add(h); grow=True
        return {k for k in s.book(day if known is None else known)[0] if ('holds',k).__str__() in got}
    def table(s,day,known=None,admit=()):
        """Everything as ordinary rules. A record counts if some grant that covers it held on the day it was sent.
        -> rules, switches, late marks, records held back"""
        known=day if known is None else known; late=s.services-s.complete(known) if known==day else s.services-s.complete(known); G,_,O=s.book(known); R=[]; W=[]; L=[]; out=[]; done=set(); mine={}; ok={}
        for k,g in G.items(): mine.setdefault(g[0],[]).append(k)
        for (w,i),(d,rule) in O.items():
            if d>day: continue
            tag=f'{w}: {i}'; free=w in s.roots or not s.enforce or (w,i) in admit; cover=[] if free else [k for k in mine.get(w,()) if fits(G[k][1],rule)]; at=None
            if not free:
                if d not in done:
                    done.add(d); a,b,c=s.authority(d,known,late); R+=[((f'{h[0]} @{d}',),tuple(f'{x} @{d}' for x in n),()) for h,n,_ in a]; W+=b; L+=c
                at=f'may say {w}/{i}'; ok.setdefault(d,None); ok[d]=s.valid(d,known) if ok[d] is None else ok[d]; live=[k for k in cover if k in ok[d]]
                if not live: out.append((w,i))
                for k in cover: R.append(((at,),(f"{('holds',k)} @{d}",),())); W.append(None); L.append(None)
            for H,N,U in norm(rule): R.append((H,N+((at,) if at else ()),U)); W.append(tag); L.append(w if w in late else None)
        spoken={n for _,(d,r) in O.items() for n in (*r[1],*r[2]) if n.startswith('grant ')}|{n for g in G.values() for n in g[1][2]|g[1][3] if n.startswith('grant ')}
        for k in G: # a grant can be disputed by name, like any other statement
            if f'grant {k[0]}/{k[1]}' in spoken: R+=[((f'grant {k[0]}/{k[1]}',),(f"{('holds',k)} @{d}",),()) for d in done]; W+=[None]*len(done); L+=[None]*len(done)
        return R,W,L,out,late
    def future(s,w,day,known):
        """Shapes of what a late service could still send about the days it hasn't confirmed."""
        k=1; sure=0
        while (w,k) in s.heard:
            e=s.heard[w,k]; sure=e[2]+1 if e[4] is None else sure; k+=1
        z=(known,len(s.heard))
        if s.__dict__.get('_z')!=z: s._z=z; s._v={}
        out=[]
        for d in range(min(sure,day),day+1):
            if d not in s._v: G=s.book(known)[0]; m=s._v[d]={}; [m.setdefault(G[k][0],[]).append(G[k][1]) for k in sorted(s.valid(d,known),key=str)]
            out+=s._v[d].get(w,[])
        return [x for x in dict.fromkeys(out) if x[0]!=ROOT_ACT]
    def ready(s,day):
        """Everything about a day, worked out once: the rules, what was held back, and a placeholder for anything a late service may still do."""
        k=(day,len(s.heard))
        if s.__dict__.get('_k')==k: return s._r
        R,W,L,held,late=s.table(day); book=s.book(day); tag=[('sent',w) if w in late else None for w in L]; say={h:n for n,h in enumerate(held)}
        for h in held: R.append(((f'may say {h[0]}/{h[1]}',),(),())); W.append(None); tag.append(('held',h))
        shapes=[(w,sh) for w in sorted(late) for sh in s.future(w,day,day)]; passes=list(dict.fromkeys(sh for w in late for g,(h,sh,more,a,b) in book[0].items() if h==w and more)) # a late service could still pass authority on
        shapes+=[(w,p) for p in passes for w in sorted(late) if (w,p) not in shapes]; freed={h for h in held for p in passes if fits(p,book[2][h][1])}
        for n,(w,(act,about,given,reads)) in enumerate(shapes):
            need=norm((['x'],list(given),[]))[0][1] if given else (); hs=(CLASH,) if act=='forbid' else ((*sorted(about),0),) if act=='limit' else (about,)
            for a,b in [((),())]+[x for r in sorted(reads) for x in (((r,),()),((),(r,)))]: R.append((hs,need+a,b)); W.append(None); tag.append(('shape',n))
        s._k=k; s._r=(Net(R,W),tag,shapes,held,late,freed); return s._r
    def near(s,q,day):
        net,tag,shapes,held,late,freed=s.ready(day); I=net.region(q); return net,tag,shapes,held,late,freed,I
    def forms(s,base,shapes,q):
        """A shape as a short list of records it could produce that matter to this question: with nothing extra, resting on something nearby, or excused by it."""
        N0=Net(base,[None]*len(base)); inside={x for r in base for z in r for x in z if isinstance(x,str)}|{x for x in q if isinstance(x,str)}|{sh[1] for _,_,sh in shapes if sh[0]=='say'}; tests=[n for r in base for z in r[:2] for n in z if not isinstance(n,str) and n[0]!='!=']+[n for n in q if not isinstance(n,str)]; out=[]
        for n,who,(act,about,given,reads) in shapes:
            need=norm((['x'],list(given),[]))[0][1] if given else (); near=[r for r in sorted(reads) if r in inside]; extra=[((),())]+[((r,),()) for r in near]+[((),(r,)) for r in near]
            if act=='forbid' and not given: extra=[e for e in extra if e[0]] # an objection has to name something
            if act=='limit': comp={N0.find(z) for z in about if z!=ZERO}; x0,y0=sorted(about); hs=[(h,) for h in dict.fromkeys([(x0,y0,0),(y0,x0,-1)]+[x for t in tests if any(N0.find(z) in comp for z in parts(t)) for x in (t,opposite(t))])] # the first two contradict each other, for a quantity nobody has mentioned yet
            else: hs=[(CLASH if act=='forbid' else about,)]
            twice=act=='limit' or act=='forbid' and len(extra)>1 # two records from one authority can matter together: limits that clash with each other, or two objections
            for copy in range(2 if twice else 1): out+=[((h,need+a,b),who,('to come',n,copy)) for h in hs for a,b in extra]
        return out
    def sure(s,q,day,ignore=(),skip=(),budget=3000):
        """Could anything still to come change this? ignore: late services taken to have nothing to add. skip: authority taken away."""
        q,flip=split(q); net,tag,shapes,held,late,freed,I=s.near(q,day); ignore=set(ignore)
        if late&s.roots-ignore: return None,None # a root may still say anything
        R=[]; W=[]; maybe={}
        for i in I:
            t=tag[i]
            if t and (t[0]=='shape' or t[0]=='held' and t[1] not in freed): continue
            if t and (t[0]=='held' or t[1] not in ignore): maybe[len(R)]=(t[0],i)
            R.append(net.rules[i]); W.append(net.switch[i])
        mine=[(n,*shapes[n]) for n in sorted({tag[i][1] for i in I if tag[i] and tag[i][0]=='shape'}) if shapes[n][0] not in ignore and shapes[n] not in skip]
        for r,w,g in s.forms(R,mine,q): maybe[len(R)]=g; R.append(r); W.append(f'{w}: still to come {len(R)}')
        ok,a=steady(Net(R,W),q,maybe,budget); return ok,(FLIP.get(a,a) if flip and ok else a)
    def now(s,q,day,admit=None):
        p,_=split(q); net,tag,*_,I=s.near(p,day); keep=[i for i in I if not tag[i] or tag[i][0]=='sent' or tag[i]==('held',admit)]; return answer(Net([net.rules[i] for i in keep],[net.switch[i] for i in keep]),q)
    def ask(s,q,day,budget=3000):
        """-> the answer on what we've heard, whether it is settled, who to wait for, and what was held back and would have mattered."""
        p,_=split(q); net,tag,shapes,held,late,freed,I=s.near(p,day); a,why=s.now(q,day); d=dict(answer=a,day=day,dispute=why[:3]); close={tag[i][1] for i in I if tag[i] and tag[i][0]=='held'}
        if held: d['held back']=[(f'{k[0]}: {k[1]}',B if B!=a else 'no difference') for k in held for B in [s.now(q,day,k)[0] if k in close else a]]
        if not late or s.sure(q,day,budget=budget)[0]: return dict(d,standing='settled')
        who=sorted({shapes[tag[i][1]][0] if tag[i][0]=='shape' else tag[i][1] for i in I if tag[i] and tag[i][0]!='held'}|late&s.roots|({w for w in late if any(g[0]==w and g[3] for g in s.book(day)[0].values())} if freed else set())); wait=list(who); rest=late-set(who)
        if len(who)>25: return dict(d,standing='so far',waiting_for=wait,unchecked=True) # too many to sort out one by one
        for w in who: # take services off the list while the rest, saying nothing new, would still settle it
            less=[x for x in wait if x!=w]
            if s.sure(q,day,ignore=less,budget=budget)[0]: wait=less
        return dict(d,standing='so far',waiting_for=wait)
    def cut(s,q,day,budget=3000):
        """The fewest authorities of late services to take away so that the answer is settled. None: no such cut. Already-sent records can't be cut."""
        from pysat.examples.hitman import Hitman
        late=s.services-s.complete(day); A=[(w,sh) for w in sorted(late) for sh in s.future(w,day,day)]
        if not s.sure(q,day,skip=A,budget=budget)[0]: return None
        with Hitman(solver='g4',htype='sorted') as H:
            pick=[]
            while True:
                if s.sure(q,day,skip=[A[i] for i in pick],budget=budget)[0]: return [A[i] for i in pick]
                keep=[i for i in range(len(A)) if i not in pick] # shrink to a smallest group that still unsettles it
                for i in list(keep):
                    less=[x for x in keep if x!=i]
                    if not s.sure(q,day,skip=[A[x] for x in range(len(A)) if x not in less],budget=budget)[0]: keep=less
                H.hit(keep); pick=H.get()
