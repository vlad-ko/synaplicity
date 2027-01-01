"""Challenge. What would have to be missing from the model for a certain answer to be wrong?

Every rule that is a belief about the world may slip: take some other value it could have had. Evidence stays as it is. A touch set is a smallest
group of beliefs whose slipping together lets the answer be otherwise. It says where a missing cause would have to act. It never says what it is."""
import os,sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../scale',here+'/../planner',here+'/../common']
from loaded import Loaded
from methods import verdict
from pysat.examples.hitman import Hitman
def order(v): return str(type(v)),v
class Challenger(Loaded):
    """definitions: rules that cannot be wrong, such as a count. assumptions: evidence that was supposed and not observed, so it may slip too."""
    def __init__(s,m,definitions=(),assumptions=()):
        s.beliefs=[]; s.slip={}; s.room={}; plain=Loaded(m); first={}
        for (n,t),x in plain.a.items():
            if n in m.get('rules',{}): first.setdefault(n,set()).update(plain.g.dom[x])
        for n,d in first.items():
            d=set(d)
            if all(type(x) is bool for x in d): d={False,True}
            s.room[n]=tuple(sorted(d,key=order))
        s.plain=plain; s.defined=set(definitions); super().__init__(m); s.assumed=[i for i in assumptions if i in s.seen]; s.beliefs=[n for n in s.slip if n in m.get('rules',{})]
        for i in s.assumed: k='assumed: '+i; s.slip[k]=s.free('?'+k,(False,True)); s.beliefs.append(k); s.seen[i]=s.g.gate('or',[s.seen[i],s.slip[k]])
        s.sat.put([x for x in {*s.slip.values(),*s.seen.values()} if s.g.op[x]!='const']); s.off={n:-s.sat.var[x] for n,x in s.slip.items()}; s.name={-l:n for n,l in s.off.items()}
    def free(s,name,dom):
        g=s.g; k=('leaf',name,dom); i=g.same.get(k)
        if i is None: g.leaves.append(len(g.op)); i=g.new(k,'leaf',(),dom,name,1)
        return i
    def at(s,n,t,new):
        d=s.a; k=(n,t)
        if k in d: return d[k]
        x=super().at(n,t,new)
        if n in s.room and n not in s.defined and len(s.room[n])>1 and not(t==0 and n in s.m.start):
            if n not in s.slip: s.slip[n]=s.free('?'+n,(False,True))
            x=d[k]=s.g.make('if',[s.slip[n],s.free(f'{n}@{t}, otherwise',s.room[n]),x])
        return x
    def can(s,l): s.sat.send(); return s.sat.S.solve(assumptions=l)
    def told(s,ev): return [s.sat.var[s.seen[i]] for i in ev if s.seen[i]!=s.g.T]
    def established(s,ask,ev):
        """The ordinary answer. Nothing may slip."""
        g=s.g.truth(s.say(ask,False)); s.sat.put([g]); x=s.sat.var[g]; base=s.told(ev)+list(s.off.values()); return verdict(s.can(base+[x]),s.can(base+[-x]))
    def touch_sets(s,ask,ev,most=40,widest=5):
        """-> (answer, touch sets from smallest up, whether the list is complete up to that width)"""
        a=s.established(ask,ev)
        if a not in('must','ruled out'): return a,[],True
        x=s.sat.var[s.g.truth(s.say(ask,False))]; other=s.told(ev)+[-x if a=='must' else x]; fixed=set(other); S=s.sat.S; out=[]; off=s.off; back={l:n for n,l in off.items()}
        with Hitman(solver='g4',htype='sorted') as H:
            started=False
            while len(out)<most:
                if started:
                    h=H.get()
                    if h is None: return a,out,True
                    if len(h)>widest: return a,out,True
                else: h=[]
                if s.can(other+[l for n,l in off.items() if n not in h]): 
                    if not h: return a,out,True
                    out.append(sorted(h)); H.block(h); continue
                core=[l for l in S.get_core() if l in back]
                for l in list(core):
                    if not s.can(other+[y for y in core if y!=l]): k=set(S.get_core()); core=[y for y in core if y!=l and y in k]
                if not core: return a,out,True # no slip at all could change it
                H.hit([back[l] for l in core]); started=True
        return a,out,False
    def lit(s,n,t): return s.a[n,t] if (n,t) in s.a else s.leaf(n)
    def checks(s,ask,ev,sets,look):
        """look: [(name, moment)] we could go and observe. -> for each one the model is sure about, what each touch set says about it:
        'flips' (it must come out the other way), 'may' or 'same'."""
        S=s.sat.S; a=s.established(ask,ev); x=s.sat.var[s.g.truth(s.say(ask,False))]; base=s.told(ev)+list(s.off.values()); other=s.told(ev)+[-x if a=='must' else x]; out=[]; goal=s.g.truth(s.say(ask,False))
        for n,t in look:
            i=s.lit(n,t)
            if i==goal or s.g.op[i]=='not' and s.g.kids[i][0]==goal or s.g.op[i]=='const': continue
            s.sat.put([i])
            if not s.can(base): return []
            w=set(S.get_model()); v=next((v for v in s.g.dom[i] if s.sat.lit(i,v) in w),None)
            if v is None: continue # nothing ties it down
            l=s.sat.lit(i,v)
            if s.can(base+[-l]): continue # the model itself is unsure, so this would test something else
            row=[]
            for T in sets:
                b=other+[y for m,y in s.off.items() if m not in T]; row.append('same' if not s.can(b+[-l]) else 'flips' if not s.can(b+[l]) else 'may')
            out.append(dict(look=f'{n}@{t}',expect=v,says=row))
        return out
    def challenge(s,ask,ev,look,weight=None,most=40,widest=5):
        """The whole operation. weight: touch set -> how seriously to take it. Without experience, smaller sets come first."""
        a,sets,done=s.touch_sets(ask,ev,most,widest); w=[(weight or (lambda T:.5**len(T)))(T) for T in sets]; cs=s.checks(ask,ev,sets,look) if sets else []
        for c in cs: c['worth']=round(sum(p*{'flips':1,'may':.5,'same':0}[y] for p,y in zip(w,c['says'])),6)
        cs=sorted([c for c in cs if c['worth']>0],key=lambda c:(-c['worth'],c['look'])); o=sorted(range(len(sets)),key=lambda i:-w[i])
        return dict(established=a,hypotheses=[dict(kind='hypothesis',touches=sets[i],tested_by=[c['look'] for c in cs if c['says'][i]=='flips'],may_show=[c['look'] for c in cs if c['says'][i]=='may']) for i in o],complete=done,next_check=cs[0] if cs else None,nothing_to_look_at=bool(sets) and not cs)
