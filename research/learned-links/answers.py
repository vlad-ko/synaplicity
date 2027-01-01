"""Two layers. What is established comes from the model and evidence alone. What a hypothesis would change is worked out beside it, in a copy."""
import copy,os,sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../planner',here+'/../common']
import planner
def model(seen,groups=()):
    """Each source shows the target unless it is wrong. At most one thing is wrong at a time. groups: sets of sources that one hidden cause could mislead together."""
    U={'target':'bool'}; R={}
    for i,x in seen.items(): U['wrong '+i]='bool'
    for k,g in enumerate(groups): U[f'shared {k}']='bool'
    for i in seen:
        bad=['or','wrong '+i,*[f'shared {k}' for k,g in enumerate(groups) if i in g]]; R['shows '+i]=['not',['=','target',bad]]
    return dict(steps=0,unknowns=U,rules=R,evidence={**{'saw '+i:dict(says=f'shows {i}@0' if x else ['not',f'shows {i}@0']) for i,x in seen.items()},'one thing':dict(says=['<=',['count',*[u for u in U if u!='target']],1])})
def ask(seen,registry):
    m=model(seen); q=dict(ask='target',evidence=list(m['evidence'])); before=copy.deepcopy(m); established=planner.answer(m,q); out=dict(established=established,if_true=[])
    for key,l in registry.links.items():
        if all(x in seen for x in l['sources']):
            w=model(seen,[l['sources']]); v=planner.answer(w,dict(ask='target',evidence=list(w['evidence'])))
            if v!=established: out['if_true'].append(dict(hypothesis=l['id'],sources=l['sources'],answer=v))
    g=[x for x in registry.groups(list(seen)) if len(x)>1]
    if g: w=model(seen,g); v=planner.answer(w,dict(ask='target',evidence=list(w['evidence']))); out['if_all_true']=v
    assert m==before and planner.answer(m,q)==established; return out
