"""Load and validate a case. Shared by both implementations; contains no query semantics."""
import json
OPS={'and','or','not','xor','iff','implies','one'}
def names(f):
    if isinstance(f,bool): return set()
    if isinstance(f,str): return {f}
    assert f[0] in OPS, f
    return set().union(*map(names,f[1:])) if len(f)>1 else set()
def load(path):
    c=json.load(open(path)) if isinstance(path,str) else path
    U=set(c['unknowns']); ids={}; branches=c.setdefault('branches',{'main':None}); intro=c.setdefault('introduced',{})
    assert len(U)==len(c['unknowns']) and set(intro)<=U
    # Conclusions and rule inputs may refer to records that arrive later. Only a withdrawal needs an existing target.
    evidence={r['id'] for r in c['log'] if r['kind']=='evidence'}
    concl={r['for'] for r in c['log'] if r['kind']=='rule'}|{x[1:] for r in c['log'] if r['kind']=='rule' for x in r['when'] if x[0]=='='}
    for i,r in enumerate(c['log'],1):
        r['revision']=i; r.setdefault('branch','main')
        assert r['id'] not in ids and r['branch'] in branches, r
        used=set()
        if r['kind']=='evidence': used=names(r['says'])
        elif r['kind']=='rule':
            assert all(x[1:] in evidence for x in r['when'] if x[0]=='@'), r
            used={x.lstrip('!') for x in r['when'] if x[0] not in '=@'}
        elif r['kind']=='withdraw': assert r['target'] in ids, r
        elif r['kind']=='decision': assert r['basis'] in concl, r
        else: raise AssertionError(r)
        assert used<=U, r
        for u in used: assert intro.get(u,r['known'])<=r['known'], (r['id'],u,'used before it was introduced')
        ids[r['id']]=r['kind']
    c['conclusions']=sorted(concl); return c
def V(branch='main',revision=None,known=None,aside=(),suppose=True):
    return dict(branch=branch,revision=revision,known=known,aside=tuple(aside),suppose=suppose)
def at_decision(case,d):
    """The view a decision-maker had: everything recorded before the decision, known by then. Records sharing its timestamp but written later are out."""
    r=next(x for x in case['log'] if x['id']==d) if isinstance(d,str) else d
    return V(r['branch'],revision=r['revision']-1,known=r['known'])
