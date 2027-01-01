"""The same engine, read once and asked many times. Three changes after the first run failed at 10,000 services:
long chains of 'or' are no longer written out as full lists of root causes, nothing carries a list of every unknown behind it,
and a change recomputes only what it reaches. What the solver is asked is the same."""
import os,sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../planner',here+'/../common']
from shared import Graph,Question,Model,Missing,before
from kernel import refs,split
from methods import Sat,verdict
class Flat(Graph):
    def gate(s,op,xs):
        stop,skip=(s.F,s.T) if op=='and' else (s.T,s.F); got=set()
        for x in xs:
            x=s.truth(x)
            if x==stop: return stop
            if x!=skip: got.add(x)
        for x in got:
            if s.op[x]=='not' and s.kids[x][0] in got: return stop
        if not got: return skip
        if len(got)==1: return got.pop()
        kids=tuple(sorted(got)); k=(op,kids); i=s.same.get(k); return s.new(k,op,kids,(False,True),None,1) if i is None else i
    def leaf(s,n,r):
        k=('leaf',n,str(r)); i=s.same.get(k)
        if i is None: i=super().leaf(n,r); s.sup[i]=1
        return i
    def more_than(s,xs,k):
        """Are more than k of these true? Counts only as far as k+1, so the work is the list times k and not the list squared."""
        have=[s.T]+[s.F]*(k+1)
        for x in xs: x=s.truth(x); have=[s.T]+[s.gate('or',[have[j],s.gate('and',[have[j-1],x])]) for j in range(1,k+2)]
        return have[k+1]
class Loaded(Question):
    def __init__(s,m):
        s.g=Flat(); s.m=m=Model(m); m.extra={}; s.ranges=m.ranges({}); s.fixed={}; s.a={}; s.b={}; s.busy=set(); s.ch=None; s.hit=set(); s.sat=Sat(s.g); s.uses={}
        for n,e in [*m.rules.items(),*m.start.items()]:
            for r in refs(e,True)|before(e): s.uses.setdefault(r,[]).append(n)
        for t in range(m.steps+1):
            for n in m.rules: s.at(n,t,False)
        s.seen={i:s.g.truth(s.say(e['says'],False)) for i,e in m.evidence.items()}; s.sat.put([x for x in {*s.a.values(),*s.seen.values()} if s.g.op[x]!='const'])
    def add(s,i,says): s.seen[i]=s.g.truth(s.say(says,False)); s.sat.put([s.seen[i]])
    def limit(s,e,item):
        """'at most k of these', the one shape that made every total matter"""
        if isinstance(e,list) and e[0]=='<=' and isinstance(e[1],list) and e[1][0]=='count' and type(e[2]) is int and len(e[1])-1>2*e[2]>=0: return s.g.neg(s.g.more_than([item(x) for x in e[1][1:]],e[2]))
    def expr(s,e,t,new):
        x=s.limit(e,lambda y:s.expr(y,t,new)); return super().expr(e,t,new) if x is None else x
    def say(s,e,new):
        x=s.limit(e,lambda y:s.say(y,new)); return super().say(e,new) if x is None else x
    def ask(s,q):
        s.ch=q.get('change'); s.b={}; s.hit=set()
        if s.ch:
            todo=list(s.ch['set']); s.hit=set(todo)
            while todo:
                for x in s.uses.get(todo.pop(),()):
                    if x not in s.hit: s.hit.add(x); todo.append(x)
        g=s.g; goal=g.truth(s.say(q['ask'],bool(s.ch))); k=q.get('known'); told=[s.seen[i] for i in q['evidence'] if k is None or s.m.evidence.get(i,{}).get('known',0)<=k] # only what was known by then
        if g.F in told: return 'contradiction'
        told=[x for x in told if x!=g.T]; fixed=g.op[goal]=='const'
        s.sat.put(told+([] if fixed else [goal])); lits=[s.sat.var[x] for x in told]; w=s.sat.solve(lits,[])
        if w is None: return 'contradiction'
        s.world=w
        if fixed: return 'must' if g.dom[goal][0] else 'ruled out'
        x=s.sat.var[goal]
        v=s.sat.holds(x,w); return verdict(v,not v) if s.sat.solve(lits+[-x if v else x],[]) is None else 'open'
