"""The shared form. A question becomes a small graph of rules over the unknowns, built only as far as the question reaches.
Identical parts are stored once and named by their content, so a part is never confused with a later version of itself."""
import itertools,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common'))
from kernel import Missing,Circular,combine as work,facts,need,refs,split,values,Model
sys.setrecursionlimit(200_000)
class TooBig(Exception): pass
ROWS=60_000
def before(e):
    if not isinstance(e,list) or e[0] in('word','fixed'): return set()
    return {e[1]} if e[0]=='was' else set().union(*[before(x) for x in e[1:]]) if len(e)>1 else set()
class Graph:
    """op: 'leaf', 'const', 'and', 'or', 'not', 'table' or 'knows'. dom: possible values. sup: bit set of the unknowns it depends on."""
    def __init__(s):
        s.op=[]; s.kids=[]; s.dom=[]; s.tab=[]; s.sup=[]; s.same={}; s.leaves=[]; s.T=s.const(True); s.F=s.const(False)
    def new(s,key,op,kids,dom,tab,sup):
        i=len(s.op); s.op.append(op); s.kids.append(kids); s.dom.append(dom); s.tab.append(tab); s.sup.append(sup); s.same[key]=i; return i
    def const(s,x):
        k=('const',type(x),x); i=s.same.get(k); return s.new(k,'const',(),(x,),None,0) if i is None else i
    def leaf(s,n,r):
        k=('leaf',n,str(r)); i=s.same.get(k)
        if i is None:
            d=tuple(values(r))
            if len(d)==1: return s.const(d[0])
            s.leaves.append(len(s.op)); i=s.new(k,'leaf',(),d,n,1<<(len(s.leaves)-1))
        return i
    def truth(s,x):
        """Anything used as true or false."""
        return x if s.dom[x]==(False,True) else s.const(bool(s.dom[x][0])) if len(s.dom[x])==1 else s.table('bool',(x,))
    def neg(s,x):
        x=s.truth(x)
        if s.op[x]=='const': return s.const(not s.dom[x][0])
        if s.op[x]=='not': return s.kids[x][0]
        k=('not',x); i=s.same.get(k); return s.new(k,'not',(x,),(False,True),None,s.sup[x]) if i is None else i
    def gate(s,op,xs):
        stop,skip=(s.F,s.T) if op=='and' else (s.T,s.F); got=set()
        for x in xs:
            x=s.truth(x)
            if x==stop: return stop
            if x==skip: continue
            if s.op[x]==op: got.update(s.kids[x])
            else: got.add(x)
        for x in got:
            if s.op[x]=='not' and s.kids[x][0] in got: return stop
        if not got: return skip
        if len(got)==1: return got.pop()
        kids=tuple(sorted(got)); k=(op,kids); i=s.same.get(k)
        if i is None:
            u=0
            for x in kids: u|=s.sup[x]
            i=s.new(k,op,kids,(False,True),None,u)
        return i
    def table(s,op,a):
        k=(op,a); i=s.same.get(k)
        if i is not None: return i
        free=[]; n=1
        for x in a:
            if len(s.dom[x])>1 and x not in free: free.append(x); n*=len(s.dom[x])
        if n>ROWS: raise TooBig(f'one rule needs {n} rows')
        at=[free.index(x) if x in free else None for x in a]; fix=[s.dom[x][0] for x in a]; t={}
        for c in itertools.product(*[s.dom[x] for x in free]): v=[fix[j] if p is None else c[p] for j,p in enumerate(at)]; t[c]=bool(v[0]) if op=='bool' else work(op,v)
        i=s.rows(tuple(free),t); s.same[k]=i; return i
    def rows(s,free,t):
        out=set(t.values())
        if len(out)==1: return s.const(out.pop())
        if len(free)==1:
            if all(c[0]==v and type(c[0]) is type(v) for c,v in t.items()): return free[0]
            if s.dom[free[0]]==(False,True) and t[(False,)] is True and t[(True,)] is False: return s.neg(free[0])
        k=('table',free,tuple(t.items())); i=s.same.get(k)
        if i is not None and {type(x) for x in s.dom[i]}=={type(x) for x in out}: return i
        u=0
        for x in free: u|=s.sup[x]
        d=(False,True) if out=={False,True} and all(type(x) is bool for x in out) else tuple(sorted(out,key=lambda x:(str(type(x)),x))); return s.new(k+(tuple(map(type,d)),),'table',free,d,t,u)
    def make(s,op,a):
        if op in('and','or'): return s.gate(op,a)
        if op=='not': return s.neg(a[0])
        if op=='count': a=[s.table('if',(s.truth(x),s.const(1),s.const(0))) for x in a]; op='+'
        if op=='if':
            c=s.truth(a[0])
            if s.op[c]=='const': return a[1] if s.dom[c][0] else a[2]
            if a[1]==a[2]: return a[1]
            b=(False,True)
            if all(s.dom[x]==b or s.dom[x] in((True,),(False,)) and type(s.dom[x][0]) is bool for x in a[1:]):
                if s.op[a[1]]=='const' or s.op[a[2]]=='const': return s.gate('and',[s.gate('or',[s.neg(c),a[1]]),s.gate('or',[c,a[2]])])
            a=[c]+a[1:]
        if op in('+','min','max'):
            if not a: return s.const(work(op,[]))
            if op!='+': a=sorted(set(a))
            x=a[0]
            for y in a[1:]: x=s.table(op,(x,y))
            return x
        if op=='=' and a[0]==a[1]: return s.T
        if op not in('=','<','<=','-','*','if'): raise Missing('operation '+str(op))
        return s.table(op,tuple(a))
    def knows(s,inner,seen):
        """True where the inner statement holds in every world that looks the same. Things seen that share no unknown with it, even through each other, cannot matter."""
        inner=s.truth(inner)
        if s.op[inner]=='const': return inner
        u=s.reach(inner); left=sorted({x for x in seen if s.sup[x]}); use=[]
        while True:
            add=[x for x in left if s.reach(x)&u]
            if not add: break
            left=[x for x in left if x not in add]; use+=add
            for x in add: u|=s.reach(x)
        if inner in use or s.op[inner]=='not' and s.kids[inner][0] in use: return inner
        kids=(inner,)+tuple(sorted(use)); k=('knows',kids); i=s.same.get(k)
        if i is None:
            v=0
            for x in use: v|=s.sup[x]
            i=s.new(k,'knows',kids,(False,True),None,v)
        return i
    def reach(s,x):
        """Unknowns behind something, including those behind what people know."""
        r=getattr(s,'_r',None)
        if r is None: r=s._r={}
        if x not in r:
            u=s.sup[x]
            for y in s.kids[x]: u|=s.reach(y)
            r[x]=u
        return r[x]
    def cone(s,tops):
        got=set(); todo=list(tops)
        while todo:
            x=todo.pop()
            if x not in got: got.add(x); todo+=s.kids[x]
        return sorted(got)
def sound(m,ch):
    """The same refusals as #60: a name nobody defined, or things that wait on each other in the same moment."""
    names=set(m.unknowns)|set(m.rules); extra=m.extra; new=(ch or {}).get('set',{}); first=(ch or {}).get('from',0)
    for n in new:
        if n not in names: raise Missing(n)
    def check(rule):
        done=set()
        for top in rule:
            if top in done: continue
            path=[(top,iter(sorted(refs(rule[top],True))))]; on={top}
            while path:
                n,it=path[-1]
                for r in it:
                    if r in extra or r in done or r in m.unknowns and r not in rule: continue
                    if r in on: raise Circular(r)
                    if r not in rule: raise Missing(r)
                    on.add(r); path.append((r,iter(sorted(refs(rule[r],True))))); break
                else: path.pop(); on.discard(n); done.add(n)
    later=dict(m.rules); start={**later,**{n:e for n,e in m.start.items() if n in later}}; check(start)
    if m.steps: check(later)
    if new:
        if first<=0: check({**start,**new})
        if m.steps and first<=m.steps: check({**later,**new})
class Question:
    """A model and a question in the shared form: told (things known to be true) and goal."""
    def __init__(s,g,m,q,fix=True):
        s.g=g; m=m if isinstance(m,Model) else Model(m); s.m=m; ch=q.get('change'); m.extra=(ch or {}).get('with',{}); need(m,q['ask'],ch); sound(m,ch); s.ranges=m.ranges(m.extra); s.ch=ch; told=facts(m,q)
        for _,f in told: need(m,f,None)
        s.deep='knows' in str(q['ask']) or any('knows' in str(f) for _,f in told); s.fixed={}; s.a={}; s.b={}; s.busy=set(); s.clash=False
        for n,x in q.get('pin',{}).items(): s.fixed[n]=x
        if fix and not s.deep:
            todo=[f for _,f in told]
            while todo: # evidence that names an unknown outright
                f=todo.pop(); v=True
                while isinstance(f,list) and f[0]=='not': f=f[1]; v=not v
                if isinstance(f,list):
                    if f[0]=='and' and v: todo+=f[1:]
                    elif f[0]=='or' and not v: todo+=[['not',x] for x in f[1:]]
                    elif f[0]=='=' and v:
                        x,y=f[1:]; 
                        if not(isinstance(x,str) and s.free(x)): x,y=y,x
                        if isinstance(x,str) and s.free(x) and (isinstance(y,int) or isinstance(y,list) and y[0]=='word'): s.fix(split(x)[1],y[1] if isinstance(y,list) else y)
                elif isinstance(f,str) and s.free(f) and s.ranges[split(f)[1]]=='bool': s.fix(split(f)[1],v)
        s.hit=set()
        if ch:
            uses={}
            for n,e in itertools.chain(m.rules.items(),m.start.items()):
                for r in refs(e,True)|before(e): uses.setdefault(r,[]).append(n)
            todo=list(ch.get('set',{})); s.hit=set(todo)
            while todo:
                for x in uses.get(todo.pop(),()):
                    if x not in s.hit: s.hit.add(x); todo.append(x)
        if q.get('pin') and not fix: s.extra_told=[(n,x) for n,x in q['pin'].items()]; s.fixed={}
        else: s.extra_told=[]
        tops=[g.truth(s.say(f,False)) for _,f in told]+[g.make('=',[s.leaf(n),g.const(x)]) for n,x in s.extra_told]; s.told=[]; s.goal=g.truth(s.say(q['ask'],bool(ch))); seen=set()
        if s.deep and q.get('pin') and fix: raise Missing('pin with knowledge') # handled by asking with fix=False
        for x in tops:
            for y in(g.kids[x] if g.op[x]=='and' else (x,)):
                if y==g.F: s.clash=True
                if y!=g.T and y not in seen: seen.add(y); s.told.append(y)
        if s.clash or any(g.op[x]=='not' and g.kids[x][0] in seen for x in s.told): s.clash=True
    def free(s,x): _,n,_=split(x); return n in s.ranges and n not in s.m.rules and (n,0) is not None
    def fix(s,n,x):
        if n in s.fixed and s.fixed[n]!=x: s.clash=True
        elif x not in values(s.ranges[n]): s.clash=True
        else: s.fixed[n]=x
    def leaf(s,n): return s.g.const(s.fixed[n]) if n in s.fixed else s.g.leaf(n,s.ranges[n])
    def at(s,n,t,new):
        """What n is at moment t, in the original history or the changed one."""
        m=s.m
        if new and (n not in s.hit or t<s.ch.get('from',0)): new=False
        d=s.b if new else s.a; k=(n,t)
        if k in d: return d[k]
        if (new,k) in s.busy: raise Circular(n)
        s.busy.add((new,k)); set_=s.ch.get('set',{}) if new else {}
        if n in set_: x=s.expr(set_[n],t,new)
        elif n in m.unknowns: x=s.leaf(n)
        elif t==0 and n in m.start: x=s.expr(m.start[n],0,new)
        elif n in m.rules: x=s.expr(m.rules[n],t,new)
        elif n in s.ranges: x=s.leaf(n)
        else: raise Missing(n)
        s.busy.discard((new,k)); d[k]=x; return x
    def expr(s,e,t,new):
        if isinstance(e,str): return s.at(e,t,new)
        if not isinstance(e,list): return s.g.const(e)
        op=e[0]
        if op=='word': return s.g.const(e[1])
        if op=='was':
            if t==0: raise Missing(e[1]+' before the beginning')
            return s.at(e[1],t-1,new)
        return s.g.make(op,[s.expr(x,t,new) for x in e[1:]])
    def say(s,e,new):
        if isinstance(e,str): old,n,t=split(e); return s.at(n,t or 0,new and not old)
        if not isinstance(e,list): return s.g.const(e)
        if e[0]=='word': return s.g.const(e[1])
        if e[0]=='knows': inner=s.say(e[3],new); return s.g.knows(inner,[s.at(n,t,new) for n,t in s.m.watched(e[1],e[2])])
        return s.g.make(e[0],[s.say(x,new) for x in e[1:]])
