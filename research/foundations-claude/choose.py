"""Choose. Is there a plan that works in every world, when each choice may use only what has been seen by then?
It is the same forgetting in a fixed order: first what is never seen, then each choice, then what was seen just before it, back to the start."""
import itertools
from pieces import Situation,TooBig
from scalars import Could
def plan_exists(m,ask,evidence,stages):
    """stages: [(names seen, choice), ...] in order. Every choice remembers all earlier stages."""
    s=Situation(m); told,g=s.pose(dict(ask=ask,evidence=evidence)); v=s.history(); find=lambda n:v.get((n,0),s.leaf.get(n)) if '@' not in n else v[n.split('@')[0],int(n.split('@')[1])]
    st=[([find(x) for x in seen],s.leaf[c]) for seen,c in stages]; keep={x for a,c in st for x in a+[c]}; ps=s.forget([s.held(x,True) for _,x in told]+[s.held(g,False)],frozenset(keep)) # worlds where the plan would fail
    for k in range(len(st)-1,-1,-1):
        seen,c=st[k]; new=[]
        for sc,rows in ps: # the plan fails only if every choice fails, and that can be checked piece by piece
            if c not in sc: new.append((sc,rows)); continue
            i=sc.index(c); out={}
            for r in rows: out.setdefault(r[:i]+r[i+1:],set()).add(r[i])
            new.append((sc[:i]+sc[i+1:],{r:True for r,x in out.items() if len(x)==len(s.dom[c])}))
        early={x for a,b in st[:k] for x in a+[b]}; gone={x for x in seen if x not in early}; ids=[s.intern(('stage',k,j,id(ps),len(s.ids)),sc,rows) for j,(sc,rows) in enumerate(new)]
        size={x:len(s.dom[x]) for x in range(len(s.dom))}; ps=s.sweep(ids,size,frozenset(x for sc,_ in new for x in sc if x not in gone),Could)
    return not all(rows for _,rows in ps),s
def every_plan(m,ask,evidence,stages):
    """Plain code. Lists every world and tries every plan."""
    from kernel import Listed
    L=Listed(m); ws=list(L.worlds(None)); ch=[c for _,c in stages]; ok=[all(x) for x in zip(*[L.truth(m['evidence'][e]['says'],ws) for e in evidence])] if evidence else [True]*len(ws); good=L.truth(ask,ws); told=[]
    look=lambda w,n:w[1][n.split('@')[0],int(n.split('@')[1])] if '@' in n else w[1].get((n,0),w[0].get(n)); views=[]
    for k in range(len(stages)): names=[x for a,_ in stages[:k+1] for x in a]+ch[:k]; views.append([tuple(look(w,n) for n in names) for w in ws])
    keys=[sorted(set(v)) for v in views]
    for plan in itertools.product(*[itertools.product((False,True),repeat=len(k)) for k in keys]):
        do=[dict(zip(k,p)) for k,p in zip(keys,plan)]
        if all(g or not o for g,o,i in zip(good,ok,range(len(ws))) if all(ws[i][0][c]==do[j][views[j][i]] for j,c in enumerate(ch))): return True
    return False
