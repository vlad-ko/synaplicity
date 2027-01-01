"""The planner. Estimates, before running, what listing and solving would cost for the part of the question that is left, and picks one."""
from shared import Graph,Question,TooBig,Missing,Circular
from methods import groups,by_list,by_sat,size,verdict
# milliseconds, fitted on practice.py cases only (fit.py)
LIST=dict(base=0.011,step=0.000134,word=0.00000048); SOLVE=dict(base=0.096,part=0.00125)
def estimate(Q):
    """-> (listing, solving) in milliseconds. Listing is nearly exact. Solving counts only the work of writing the rules down, so it is a lower bound."""
    g=Q.g; main,others=groups(Q); L=LIST['base']; parts=0
    for u,xs in [main]+others:
        w=size(g,u); big=w>1<<22; steps=0; split=0
        for i in g.cone(xs):
            op=g.op[i]
            if op in('and','or'): k=len(g.kids[i]); steps+=k; parts+=k+1
            elif op=='table': k=len(g.tab[i]); steps+=k*(len(g.kids[i])+1); parts+=k+len(g.dom[i])
            elif op=='knows':
                k=1
                for x in g.kids[i][1:]: k=min(w,k*len(g.dom[x]))
                split+=2*k; parts+=4*len(g.kids[i])
            else: steps+=1; parts+=1
        L=float('inf') if big else L+(steps+split)*(LIST['step']+LIST['word']*w/64)
    return L,SOLVE['base']+SOLVE['part']*parts
def choose(Q):
    if Q.clash: return 'list',(0,0)
    l,s=estimate(Q); return ('list' if 1.5*l<s else 'solve'),(l,s) # listing touches more fresh memory than the fit could see
def answer(m,q,log=None):
    """The whole engine: read, estimate, answer. Falls back to the solver from #60 only when one rule is too big for the shared form."""
    try:
        Q=Question(Graph(),m,q,fix=not('pin' in q and 'knows' in str(q))); way,cost=choose(Q)
        if log is not None: log.update(way=way,cost=cost)
        return verdict(*(by_list(Q) if way=='list' else by_sat(Q)))
    except Missing: return 'no rule'
    except Circular: return 'circular'
    except TooBig:
        from symbolic import Symbolic
        if log is not None: log['way']='old solver'
        return Symbolic(m,60000).answer(q)['answer']
