"""K1 to K3. The chance of a conclusion from the chance that each switch is really on. python3 chance.py 400 [first seed]

A record is one switch however many times it arrives, so repeating it can't raise anything. 'chance' refuses rather than guess."""
import itertools,json,random,sys
from reasons import Reasons
class Refused(Exception): pass
def exact(R,goal,p):
    """Split on one switch at a time. Stop as soon as the goal is certain or out of reach. Same remaining situation, same answer."""
    near=R.near(goal); g=R.id.get(goal); sw=[x for x in p if R.id.get(x) in near]; memo={}
    def go(i,on):
        low=R.close(on,near)
        if g in low: return 1.0
        high=R.close([*on,*sw[i:]],near)
        if g not in high: return 0.0
        k=(i,frozenset(low),frozenset(high))
        if k not in memo: x=sw[i]; memo[k]=p[x]*go(i+1,[*on,x])+(1-p[x])*go(i+1,on)
        return memo[k]
    return go(0,[])
def bounds(R,goal,p,linked):
    """Some switches may depend on each other in an unknown way. The lowest and highest chance over every dependence that keeps each one's own chance."""
    import numpy as np
    from scipy.optimize import linprog
    L=sorted(linked); rest={x:v for x,v in p.items() if x not in linked}; C=list(itertools.product((1,0),repeat=len(L))); val=[]
    for c in C: on=[x for x,v in zip(L,c) if v]; val.append(exact(R,goal,{**rest,**{x:1.0 if v else 0.0 for x,v in zip(L,c)}}))
    A=[[1]*len(C)]+[[c[i] for c in C] for i in range(len(L))]; b=[1]+[p[x] for x in L]; out=[]
    for s in(1,-1): z=linprog(s*np.array(val),A_eq=A,b_eq=b,bounds=(0,None),method='highs'); out.append(s*z.fun)
    return out
def chance(R,goal,on,p,supposed=(),linked=(),clash='conflict'):
    """on: switches that are claimed. p: how reliable each is. -> what may honestly be said."""
    near=R.near(goal); used=[x for x in on if R.id.get(x) in near]
    if R.holds(clash,on): return dict(refused='the evidence contradicts itself',about=R.breaks(clash,on))
    s=[x for x in used if x in supposed]
    if s: return dict(refused='rests on something only supposed',about=s)
    m=[x for x in used if x not in p]
    if m: return dict(refused='no stated reliability',about=m)
    l=[x for x in used if x in linked]; q={x:p[x] for x in used}
    if len(l)>1: a,b=bounds(R,goal,q,l); return dict(between=[round(a,6),round(b,6)],because='these may depend on each other',about=l)
    return dict(chance=round(exact(R,goal,q),6))
def listing(reasons,goal,p):
    """The reference: every combination, with a plain sweep."""
    X=list(p); t=0
    for c in itertools.product((1,0),repeat=len(X)):
        have={x for x,v in zip(X,c) if v}; grow=True; w=1
        for x,v in zip(X,c): w*=p[x] if v else 1-p[x]
        while grow:
            grow=False
            for h,b in reasons:
                if h not in have and all(x in have for x in b): have.add(h); grow=True
        t+=w*(goal in have)
    return t
def run(count,start):
    T=dict(cases=0,K1_wrong=0,repeat_changed_it=0,or_shared=0,or_overstated=0,or_understated=0,or_gap=[],and_shared=0,and_understated=0,range_cases=0,range_missed=0,one_number_off_by_5_points=0,range_width=[])
    for seed in range(start,start+count):
        r=random.Random(seed); E=[f'e{i}' for i in range(r.randint(3,8))]; p={e:r.choice([.5,.6,.7,.8,.9,.95]) for e in E}; S=[]; cl=[]
        for i in range(r.randint(2,4)): # each service supports its claim from its own choice of the same records
            for j in range(r.randint(1,2)): S.append((f'c{i}',tuple(r.sample(E,r.randint(1,2)))))
            cl.append(f'c{i}')
            if r.random()<.3 and i: S.append((f'c{i}',(f'c{i-1}',))); S.append((f'c{i-1}',(f'c{i}','e0')))
        S+=[('any',(c,)) for c in cl]+[('all',tuple(cl))]; R=Reasons(S); T['cases']+=1; one={c:exact(R,c,p) for c in cl}
        for g in('any','all'): T['K1_wrong']+=abs(exact(R,g,p)-listing(S,g,p))>1e-9
        twice=Reasons(S+[(f'copy {h}',b) for h,b in S]+[('any',(f'copy {c}',)) for c in cl]+[('any',('any',))]+S); T['repeat_changed_it']+=abs(exact(twice,'any',p)-exact(R,'any',p))>1e-12
        use={c:{R.name[i] for i in R.near(c)}&set(E) for c in cl}; shared=any(use[a]&use[b] for a,b in itertools.combinations(cl,2)); n=1; m=1
        for c in cl: n*=1-one[c]; m*=one[c]
        if shared: a,b=exact(R,'any',p),exact(R,'all',p); T['or_shared']+=1; T['or_overstated']+=1-n>a+1e-9; T['or_understated']+=1-n<a-1e-9; T['or_gap'].append(1-n-a); T['and_shared']+=1; T['and_understated']+=m<b-1e-9
        if len(E)<=6: # two or three sources with a real but unknown dependence
            L=r.sample(E,r.randint(2,3)); C=list(itertools.product((1,0),repeat=len(L))); w=[r.random()**4 for _ in C]; t=sum(w); w=[x/t for x in w]; q={**p,**{x:sum(v for c,v in zip(C,w) if c[i]) for i,x in enumerate(L)}}
            for g in('any','all'):
                real=sum(v*exact(R,g,{**q,**{x:float(z) for x,z in zip(L,c)}}) for c,v in zip(C,w)); lo,hi=bounds(R,g,q,L); T['range_cases']+=1; T['range_missed']+=not lo-1e-7<=real<=hi+1e-7; T['one_number_off_by_5_points']+=abs(exact(R,g,q)-real)>.05; T['range_width'].append(hi-lo)
    for k in('or_gap','range_width'): v=sorted(T[k]); T[k]=dict(median=round(v[len(v)//2],3),largest=round(v[-1],3))
    return T
def refusals():
    R=Reasons([('late',('probe',)),('late',('translation','their clock')),('conflict',('on time log','late log'))]); p={'probe':.9,'their clock':.8,'translation':.95,'on time log':.9,'late log':.9}
    return dict(ordinary=chance(R,'late',['probe'],p),no_reliability=chance(R,'late',['probe','their clock','translation'],{'probe':.9}),only_supposed=chance(R,'late',['probe','their clock','translation'],p,supposed=['translation']),may_be_linked=chance(R,'late',['probe','their clock','translation'],p,linked=['probe','their clock']),contradiction=chance(R,'late',['probe','on time log','late log'],p),possible_but_never_seen=dict(chance=chance(R,'late',['probe'],{'probe':0.0}).get('chance'),still_possible=R.holds('late',['probe'])))
if __name__=='__main__':
    a=run(int(sys.argv[1]),int(sys.argv[2]) if sys.argv[2:] else 0); b=refusals(); print(json.dumps(a)); print(json.dumps(b)); sys.exit(bool(a['K1_wrong']+a['repeat_changed_it']+a['range_missed']) or sum('refused' in x for x in b.values())!=3)
