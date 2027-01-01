"""The same four verbs without listing worlds. Every rule at every moment is a separate fact, so an answer can name the ones it rests on."""
import z3
from kernel import Model,Missing,Circular,facts,need,refs,split,values
class Symbolic:
    def __init__(s,m,ms=20000): s.model=Model(m); s.ms=ms; s.words={}; s.n=0; s.searches=0
    def word(s,w): return z3.IntVal(s.words.setdefault(w,1000003+len(s.words)))
    def fresh(s,r,tag):
        """A new unknown and the limits on its value."""
        s.n+=1; name=f'{tag}!{s.n}'
        if r=='bool': return z3.Bool(name),[]
        v=z3.Int(name); xs=values(r); return v,[v>=xs[0],v<=xs[-1]] if type(xs[0]) is int else [z3.Or([v==s.word(x) for x in xs])]
    def work(s,e,now,was):
        if isinstance(e,bool): return z3.BoolVal(e)
        if isinstance(e,int): return z3.IntVal(e)
        if isinstance(e,str): return now(e)
        op=e[0]
        if op=='word': return s.word(e[1])
        if op in('was','fixed'): return was(e[1]) if op=='was' else now(e[1],True)
        a=[s.work(x,now,was) for x in e[1:]]; return s.join(op,a)
    def join(s,op,a):
        if op=='if': return z3.If(*a)
        if op=='and': return z3.And(a)
        if op=='or': return z3.Or(a)
        if op=='not': return z3.Not(a[0])
        if op=='=': return a[0]==a[1]
        if op=='<': return a[0]<a[1]
        if op=='<=': return a[0]<=a[1]
        if op=='+': return z3.Sum(a)
        if op=='-': return a[0]-a[1]
        if op=='*': return a[0]*a[1]
        if op=='count': return z3.Sum([z3.If(x,1,0) for x in a])
        if op in('min','max'):
            r=a[0]
            for x in a[1:]: r=z3.If(x<r if op=='min' else x>r,x,r)
            return r
        raise Missing('operation '+str(op))
    def run(s,frame,u,named=None,same=None,only=None):
        """Work a history out. named: a list that receives each rule as its own fact. same: an earlier run that unchanged rules can share."""
        v={}
        for (n,t),e in frame:
            if only is not None and (n,t) not in only: continue
            if same and same[1].get((n,t))==e and all((d in s.model.extra) or v.get((d,k)) is same[0].get((d,k)) for d,k in s.inputs(e,t)): v[n,t]=same[0][n,t]; continue
            def was(x):
                if t==0: raise Missing(x+' before the beginning')
                return v[x,t-1]
            x=s.work(e,lambda k,fixed=False:u[k] if fixed or (k,t) not in v else v[k,t],was)
            if named is None or isinstance(e,list) and e[0]=='fixed': v[n,t]=x; continue
            s.n+=1; c=z3.Const(f'{n}@{t}!{s.n}',x.sort()); named.append(((n,t,same is not None),c==x)); v[n,t]=c
        return v
    def cone(s,frames,said):
        """Every rule that could matter to these statements, in either history."""
        need_=set(); todo=[(split(r)[1],split(r)[2] or 0) for e in said for r in refs(e)]; f=[dict(x) for x in frames]
        while todo:
            k=todo.pop()
            if k in need_ or k not in f[0]: continue
            need_.add(k); todo+=[x for d in f for x in s.inputs(d[k],k[1])]
        return need_
    def inputs(s,e,t):
        if isinstance(e,str): return [(e,t)]
        if not isinstance(e,list) or e[0] in('word','fixed'): return []
        if e[0]=='was': return [(e[1],t-1)]
        return [x for y in e[1:] for x in s.inputs(y,t)]
    def truth(s,e,u,a,b,frames):
        if isinstance(e,bool): return z3.BoolVal(e)
        if isinstance(e,int): return z3.IntVal(e)
        if isinstance(e,str): old,n,t=split(e); v=a if old else b; return v[n,t or 0] if (n,t or 0) in v else u[n]
        if e[0]=='word': return s.word(e[1])
        if e[0]=='knows':
            u2={}; lim=[]
            for n,r in s.model.ranges(s.model.extra).items():
                u2[n],l=s.fresh(r,n); lim+=l
            a2=s.run(frames[0],u2); b2=s.run(frames[1],u2) if frames[1] is not frames[0] else a2; free=list(u2.values())
            alike=[b2[x]==b[x] for x in s.model.watched(e[1],e[2])]; return z3.ForAll(free,z3.Implies(z3.And(lim+alike),s.truth(e[3],u2,a2,b2,frames)))
        return s.join(e[0],[s.truth(x,u,a,b,frames) for x in e[1:]])
    def pose(s,q):
        ch=q.get('change'); m=s.model; m.extra=(ch or {}).get('with',{}); need(m,q['ask'],ch); f0=m.frame(None); f1=m.frame(ch) if ch else f0; u={}; lim=[]
        for n,r in m.ranges(m.extra).items(): u[n],l=s.fresh(r,n); lim+=l
        for n,x in q.get('pin',{}).items(): lim.append(u[n]==x)
        named=[]; told=[]; only=None
        if 'knows' not in str(q['ask']): only=s.cone([f0,f1],[q['ask']]+[x for _,x in facts(m,q)])
        a=s.run(f0,u,named,None,only); b=s.run(f1,u,named,(a,dict(f0)),only) if ch else a
        for i,f in facts(m,q): need(m,f,None); told.append((i,s.truth(f,u,a,a,(f0,f0))))
        return u,lim,named,told,s.truth(q['ask'],u,a,b,(f0,f1)),(a,b)
    def answer(s,q,why=False):
        try: u,lim,named,told,goal,(a,b)=s.pose(q)
        except Missing as x: return dict(answer='no rule',name=str(x))
        except Circular as x: return dict(answer='circular',name=str(x))
        sol=z3.Solver(); sol.set('timeout',s.ms); sol.add(lim); tag={}
        for k,f in [(('rule',)+k,f) for k,f in named]+[(('evidence',i),f) for i,f in told]:
            p=z3.Bool(f'use!{len(tag)}'); tag[p]=k; sol.add(z3.Implies(p,f))
        side={}; proof={}
        for want in(True,False):
            s.searches+=1; r=sol.check(list(tag)+[goal if want else z3.Not(goal)])
            if r==z3.unknown: return dict(answer='stopped',reason=sol.reason_unknown())
            side[want]=r==z3.sat
            if r==z3.sat and why: m=sol.model(); back={v:k for k,v in s.words.items()}; side[want,'world']={n:s.plain(m.eval(x,model_completion=True),back) for n,x in u.items()}
            if r==z3.unsat and why: proof[want]=s.shrink(sol,[p for p in sol.unsat_core() if p in tag],goal if want else z3.Not(goal),tag)
        out=dict(answer='open' if side[True] and side[False] else 'must' if side[True] else 'ruled out' if side[False] else 'contradiction')
        if why:
            if out['answer']=='open': out.update(example=side[True,'world'],counterexample=side[False,'world'])
            elif out['answer']=='contradiction': out['conflict']=s.say(s.shrink(sol,[p for p in tag],z3.BoolVal(True),tag))
            else: out.update(example=side[True,'world'] if side[True] else side[False,'world'],rests_on=s.say(proof[not side[True]]))
        return out
    def plain(s,x,back): return z3.is_true(x) if z3.is_bool(x) else back.get(x.as_long(),x.as_long())
    def shrink(s,sol,core,goal,tag):
        core=list(core)
        for p in sorted(core,key=lambda p:tag[p][0]=='evidence'):
            rest=[x for x in core if x is not p]
            if sol.check(rest+[goal])==z3.unsat: core=rest
        return [tag[p] for p in core]
    def say(s,l): return dict(evidence=sorted(k[1] for k in l if k[0]=='evidence'),rules=sorted(f"{k[1]}@{k[2]}" for k in l if k[0]=='rule'))
