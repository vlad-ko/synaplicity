"""Keep, Change, See, Ask. One small language for worlds that are only partly known. It contains no word from any application.

A model is data:
  steps      how many moments follow moment 0
  unknowns   name -> "bool", [lowest, highest] or a list of words. One value per world, fixed for its whole history
  start      name -> value at moment 0
  rules      name -> how it is worked out at every moment
  sees       person -> the names that person can observe, as they happen
  evidence   id -> {"says": statement, "known": when we learned it}
Expressions: a number, true, false, "name" (now), ["word", "x"], ["was", "name"] (one step earlier) and
  if, and, or, not, =, <, <=, +, -, *, min, max, count. Statements also use "name@3" for a moment, "~name@3" for the
  unchanged history, and ["knows", person, moment, statement], which can be nested.
A question is data too: {"ask": statement, "evidence": [ids], "known": moment, "change": {"from": m, "set": {...}}, "least": {...}}"""
import itertools
class Missing(Exception): pass
class Circular(Exception): pass
OPS={'if','and','or','not','=','<','<=','+','-','*','min','max','count'}
def refs(e,now=False):
    """Names an expression uses. now: only those needed at the same moment."""
    if isinstance(e,str): return {e}
    if not isinstance(e,list): return set()
    if e[0]=='word': return set()
    if e[0]=='was': return set() if now else {e[1]}
    if e[0]=='knows': return refs(e[3],now)
    return set().union(*[refs(x,now) for x in e[1:]]) if len(e)>1 else set()
class Model:
    def __init__(s,m):
        s.m=m; s.steps=m.get('steps',0); s.unknowns=dict(m['unknowns']); s.rules=m.get('rules',{}); s.start=m.get('start',{}); s.sees=m.get('sees',{}); s.evidence=m.get('evidence',{})
    def frame(s,change=None):
        """(name, moment) -> expression, in an order that can be worked out. A change replaces rules from its moment on."""
        names=list(s.unknowns)+list(s.rules); set_=(change or {}).get('set',{}); first=(change or {}).get('from',0); out=[]
        for n in set_:
            if n not in names: raise Missing(n)
        for t in range(s.steps+1):
            now={}
            for n in names:
                now[n]=set_[n] if n in set_ and t>=first else ['fixed',n] if n in s.unknowns else s.start[n] if t==0 and n in s.start else s.rules[n]
            done=[]; open_=set()
            def visit(n):
                if n in done: return
                if n in open_: raise Circular(n)
                if n not in now: raise Missing(n)
                open_.add(n); e=now[n]
                if not(isinstance(e,list) and e[0]=='fixed'):
                    for r in sorted(refs(e,True)):
                        if r not in s.extra: visit(r)
                open_.discard(n); done.append(n)
            for n in names: visit(n)
            out+=[((n,t),now[n]) for n in done]
        return out
    extra={}
    def ranges(s,also=None): return {**s.unknowns,**(also or {})}
    def watched(s,who,moment):
        """What this person has seen by now. Something fixed for the whole history is seen from the start."""
        return [(n,t) for n in s.sees[who] for t in ([0] if n in s.unknowns else range(moment+1))]
def values(r): return [False,True] if r=='bool' else list(range(r[0],r[1]+1)) if len(r)==2 and all(type(x) is int for x in r) else list(r)
def split(name):
    """'~x@3' -> (unchanged history?, 'x', 3)"""
    old=name.startswith('~'); n,_,t=name.lstrip('~').partition('@'); return old,n,int(t) if t else None
def combine(op,a):
    if op=='if': return a[1] if a[0] else a[2]
    if op=='and': return all(a)
    if op=='or': return any(a)
    if op=='not': return not a[0]
    if op=='=': return a[0]==a[1]
    if op=='<': return a[0]<a[1]
    if op=='<=': return a[0]<=a[1]
    if op=='+': return sum(a)
    if op=='-': return a[0]-a[1]
    if op=='*': return a[0]*a[1]
    if op=='min': return min(a)
    if op=='max': return max(a)
    if op=='count': return sum(map(bool,a))
    raise Missing('operation '+str(op))
def facts(model,q):
    ids=q.get('evidence',[]); k=q.get('known')
    return [(i,model.evidence[i]['says']) for i in ids if k is None or model.evidence[i].get('known',0)<=k]
def need(model,e,change):
    """Refuse a statement about something the model does not contain."""
    for r in refs(e):
        _,n,t=split(r)
        if n not in model.unknowns and n not in model.rules and n not in (change or {}).get('with',{}): raise Missing(n)
        if n in model.rules and (t is None or t>model.steps): raise Missing(r)
class Listed:
    """Lists every world. Slow, and the reference for everything else."""
    def __init__(s,m): s.model=Model(m) if isinstance(m,dict) else m
    def worlds(s,change):
        m=s.model; m.extra=(change or {}).get('with',{}); names=m.ranges(m.extra); frames=[m.frame(None),m.frame(change)] if change else [m.frame(None)]
        for pick in itertools.product(*[values(r) for r in names.values()]):
            u=dict(zip(names,pick)); runs=[]
            for f in frames:
                v={}
                for (n,t),e in f: v[n,t]=s.work(e,t,v,u)
                runs.append(v)
            yield u,runs[0],runs[-1]
    def work(s,e,t,v,u):
        if isinstance(e,(bool,int)): return e
        if isinstance(e,str): return v[e,t] if (e,t) in v else u[e]
        if e[0]=='fixed': return u[e[1]]
        if e[0]=='word': return e[1]
        if e[0]=='was':
            if t==0: raise Missing(e[1]+' before the beginning')
            return v[e[1],t-1]
        return combine(e[0],[s.work(x,t,v,u) for x in e[1:]])
    def truth(s,e,ws):
        """The statement's value in every world. Knowing is holding in every world that looks the same to that person."""
        if isinstance(e,(bool,int)): return [e]*len(ws)
        if isinstance(e,str):
            old,n,t=split(e); return [(a if old else b)[n,t or 0] if (n,t or 0) in b else u[n] for u,a,b in ws]
        if e[0]=='word': return [e[1]]*len(ws)
        if e[0]=='knows':
            inner=s.truth(e[3],ws); look=s.model.watched(e[1],e[2]); keys=[tuple(b[x] for x in look) for _,_,b in ws]; sure={}
            for k,x in zip(keys,inner): sure[k]=sure.get(k,True) and bool(x)
            return [sure[k] for k in keys]
        parts=[s.truth(x,ws) for x in e[1:]]; return [combine(e[0],list(x)) for x in zip(*parts)]
    def answer(s,q):
        ch=q.get('change')
        try:
            need(s.model,q['ask'],ch); ws=list(s.worlds(ch)); keep=[True]*len(ws)
            for _,f in facts(s.model,q):
                need(s.model,f,None); keep=[k and bool(x) for k,x in zip(keep,s.truth(f,[(u,a,a) for u,a,b in ws]))]
            for n,x in q.get('pin',{}).items(): keep=[k and u[n]==x for k,(u,_,_) in zip(keep,ws)]
            got={bool(x) for x,k in zip(s.truth(q['ask'],ws),keep) if k}
        except Missing as x: return dict(answer='no rule',name=str(x))
        except Circular as x: return dict(answer='circular',name=str(x))
        return dict(answer='contradiction' if not got else 'open' if len(got)==2 else 'must' if True in got else 'ruled out',worlds=sum(keep))
def least(engine,q):
    """The smallest amount of a change for which the statement must hold, or could. Keep the worlds with that amount, then ask. Not a new verb.
    The amount stays an unknown in everyone else's eyes unless they can see it. A rule replaced outright is known to all."""
    l=q['least']; ch={**q['change'],'with':{l['name']:l['range']}}
    for x in range(l['range'][0],l['range'][1]+1):
        a=engine.answer({**q,'change':ch,'pin':{l['name']:x}})['answer']
        if a=='must' or a=='open' and l['mode']=='could': return dict(answer=x)
        if a not in('open','ruled out'): return dict(answer=a)
    return dict(answer=None)
def ask(engine,q): return least(engine,q) if 'least' in q else engine.answer(q)
