"""What can still change this answer? Only what reaches it. Built on #82's engine.

Differs from #84 in two ways. Two 'unless' conclusions that collide are a dispute between those two, and nothing else is touched.
And instead of guessing cautiously, it tries what might still arrive, deciding one thing at a time and dropping whatever stops mattering."""
import os,sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../relations']
from relate import Rules,Question,relation,ZERO,CLASH,opposite
FLIP={'must':'ruled out','ruled out':'must'}
def norm(rule):
    """(heads, needs, unless) in text -> the engine's own form, as one or more rules."""
    R=Rules(); R.add(*rule,None); return R.rules
def parts(x): return [] if isinstance(x,str) else [q for q in x[-3:-1] if q!=ZERO]
def split(q):
    if isinstance(q,tuple) and not isinstance(q[0],str): return q,False
    r=relation(q) if isinstance(q,str) else q
    return ((q,),False) if r is None else (((r[1],r[2],r[3]),(r[2],r[1],-r[3])),True) if r[0]=='!=' else (tuple(r),False)
class Calm(Question):
    """#82's reasoning. Where defaults collide, only exceptions somebody could actually derive stay possible, instead of all of them."""
    def established(s,active):
        e=super().established(active)
        if e!='all': return e
        got=set(); grow=True; rules=[s.R.rules[i] for i in active]
        while grow:
            grow=False
            for H,N,_ in rules:
                if any(isinstance(h,str) and h not in got for h in H) and all(not isinstance(n,str) or n in got for n in N): got|={h for h in H if isinstance(h,str)}; grow=True
        return got&s.R.except_
class Net:
    """Many rules, indexed once, so a question touches only its own neighborhood."""
    def __init__(s,rules,switch):
        s.rules=list(rules); s.switch=list(switch); s.Q={}; s.by={}; s.use={}; s.need={}; s.memo={}
        for H,_,_ in s.rules:
            for h in H:
                p=parts(h)
                if len(p)==2: s.Q[s.find(p[0])]=s.find(p[1])
        for i,(H,N,U) in enumerate(s.rules):
            for h in H:
                for k in s.keys(h): s.by.setdefault(k,[]).append(i)
            for n in N:
                for k in s.keys(n): s.use.setdefault(k,[]).append(i)
        s._may=None
    def find(s,x):
        while s.Q.setdefault(x,x)!=x: s.Q[x]=s.Q[s.Q[x]]; x=s.Q[x]
        return x
    def keys(s,x): return [] if x==CLASH else [x] if isinstance(x,str) else list({('q',s.find(z)) for z in parts(x)})
    def grow(s,got,start):
        """Every statement somebody could reach, taking any comparison as possible."""
        todo=list(start); left=s._left if got is s._may else None; new=set()
        seen=lambda x:x in got or x in new
        cnt={}
        while todo:
            x=todo.pop()
            if seen(x): continue
            new.add(x)
            for i in s.use.get(x,()):
                H,N,_=s.rules[i]
                if all(not isinstance(n,str) or seen(n) for n in N): todo+=[h for h in H if isinstance(h,str) and not seen(h)]
        return new
    def may(s):
        if s._may is None: s._left=None; s._may=set(); s._may=s.grow(set(),[h for H,N,_ in s.rules if not any(isinstance(n,str) for n in N) for h in H if isinstance(h,str)])
        return s._may
    def region(s,q):
        """The rules that could bear on this question: what it rests on, and every possible collision with any of that."""
        may=s.may(); extra=s.grow(may,[x for x in q if isinstance(x,str) and x not in may]); ok=lambda i:all(not isinstance(n,str) or n in may or n in extra for n in s.rules[i][1])
        S=set(); I=set(); F=set(); todo=[k for x in q for k in s.keys(x)]
        while todo:
            k=todo.pop()
            if k in S: continue
            S.add(k)
            for i in s.by.get(k,()):
                if ok(i) and i not in I:
                    I.add(i); H,N,U=s.rules[i]; todo+=[y for x in (*H,*N,*U) for y in s.keys(x)] if any(not isinstance(h,str) for h in H) else [y for x in (*N,*U) for y in s.keys(x)]
            ahead=[k]
            while ahead: # where could this run into something that says it can't be?
                x=ahead.pop()
                if x in F: continue
                F.add(x)
                for i in s.use.get(x,()):
                    if not ok(i): continue
                    H,N,U=s.rules[i]
                    for h in H:
                        if h==CLASH:
                            if i not in I: I.add(i); todo+=[y for n in (*N,*U) for y in s.keys(n)]
                        elif isinstance(h,str): ahead.append(h)
                        else: I.add(i); todo+=[y for z in (*H,*N,*U) for y in s.keys(z)]
        return sorted(I)
    def part(s,keep): return Net([s.rules[i] for i in keep],[s.switch[i] for i in keep])
    def value(s,q,limit=400):
        """-> must, ruled out, open, undecided, depends (who is right), broken, or stopped."""
        limit=max(5,limit//(1+len(s.rules)//40)) # a bigger tangle gets fewer tries, so one question can't run away
        R=Rules(); R.rules=s.rules; R.switch=s.switch; R.except_={u for r in s.rules for u in r[2]}; E=Calm(R); on=[w for w in dict.fromkeys(s.switch) if w is not None]
        def one(on):
            low,up=E.applies(on)
            if E.one(low,[CLASH])=='contradiction': return None
            a=E.one(low,list(q)); return a if low==up or a in FLIP or E.one(up,list(q))==a else 'undecided'
        a=one(on); s.conflicts=[]
        if a is not None: return a
        if one([]) is None and not R.except_: return 'broken'
        C,found=E.conflicts(on,tries=5*limit)
        if any(isinstance(g,tuple) for g in found): return 'stopped'
        if not C or any(not c for c in C): return 'broken' # records nobody disputes contradict each other
        from pysat.examples.hitman import Hitman
        s.conflicts=C; out=set(); n=0
        with Hitman(bootstrap_with=C,solver='g4',htype='lbx') as H:
            for fix in H.enumerate():
                n+=1
                if n>limit: return 'stopped'
                f=set(fix); out.add(one([w for w in on if w not in f]) or 'undecided')
                if len(out)>1: return 'depends'
        return out.pop()
def answer(net,q,limit=400):
    """-> (the answer, any conflict it turns on)."""
    q,flip=split(q); P=net.part(net.region(q)); a=P.value(q,limit); return (FLIP.get(a,a) if flip else a),P.conflicts
def steady(net,q,maybe,budget=3000):
    """Does the answer come out the same whatever the 'maybe' rules turn out to be? maybe: index -> group. At most one rule of a group is so.
    -> (True, answer), (False, two different ways), or (None, None) when it ran out of budget."""
    q,flip=split(q); left=[budget]; seen={}
    def go(rules,switch,tag):
        left[0]-=.2+len(rules)/200 # every step costs, not only finished ones
        if left[0]<0: raise OverflowError
        N=Net(rules,switch); I=N.region(q); rules=[rules[i] for i in I]; switch=[switch[i] for i in I]; tag=[tag[i] for i in I]; groups=list(dict.fromkeys(t for t in tag if t is not None))
        if not groups:
            k=tuple(sorted(map(repr,zip(rules,switch))))
            if k not in seen:
                left[0]-=1+len(rules)//40
                if left[0]<0: raise OverflowError
                seen[k]=Net(rules,switch).value(q)
                if seen[k]=='stopped': raise OverflowError
            vals.add(seen[k])
            if len(vals)>1: raise StopIteration
            return
        g=max(groups,key=lambda t:tag.count(t)); mine=[i for i,t in enumerate(tag) if t==g]
        for pick in [None,*mine]: keep=[i for i in range(len(rules)) if tag[i]!=g or i==pick]; go([rules[i] for i in keep],[switch[i] for i in keep],[None if i==pick else tag[i] for i in keep])
    vals=set()
    try: go(net.rules,net.switch,[maybe.get(i) for i in range(len(net.rules))])
    except StopIteration: return False,tuple(sorted(map(str,vals)))
    except OverflowError: return None,None
    a=vals.pop(); return True,(FLIP.get(a,a) if flip else a)
