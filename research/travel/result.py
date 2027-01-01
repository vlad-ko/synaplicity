"""A result that can travel. Plain Python, no packages, no access to any store.

names      the answer, and the names it shares with other services
possible   every combination of those names that is still possible. Everything private has been forgotten
means      shared name -> id of its definition. Two services mean the same thing only if these match
rests_on   source -> [day it was read, digest of the evidence used]
supposing  hypotheses it was worked out under. They travel with it and are never dropped
left_out   definition ids it also depends on, but doesn't carry. Answers stay right, and some may be withheld
count      optional: how many private possibilities stand behind each combination"""
import hashlib,itertools,json
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()[:12]
class Refused(Exception): pass
def make(names,possible,means,source,day,evidence,view,supposing=(),left_out=(),count=None):
    return dict(names=list(names),possible=[''.join('01'[v] for v in p) for p in possible],means=dict(means),rests_on={source:[day,digest(evidence)]},view=view,supposing=sorted(supposing),left_out=sorted(left_out),count=count)
def combine(a,b):
    """Keep what both allow."""
    if a['view']!=b['view']: raise Refused('different observers')
    for n in set(a['names'])&set(b['names']):
        if a['means'].get(n)!=b['means'].get(n) or n not in a['means']: raise Refused('different meanings of '+n)
    shared=set(a['rests_on'])&set(b['rests_on'])
    for x in shared:
        if a['rests_on'][x]!=b['rests_on'][x]: raise Refused('different days or evidence from '+x)
    A,B=a['names'],b['names']; both=[n for n in A if n in B]; new=[i for i,n in enumerate(B) if n not in A]; ia=[A.index(n) for n in both]; ib=[B.index(n) for n in both]; by={}
    for j,p in enumerate(b['possible']): by.setdefault(tuple(p[i] for i in ib),[]).append(j)
    rows=[(i,j) for i,p in enumerate(a['possible']) for j in by.get(tuple(p[k] for k in ia),())]
    # a count multiplies private possibilities, so it is only right when no source stands behind both
    ok=a['count'] is not None and b['count'] is not None and not shared
    return dict(names=A+[B[i] for i in new],possible=[a['possible'][i]+''.join(b['possible'][j][k] for k in new) for i,j in rows],means={**a['means'],**b['means']},rests_on={**a['rests_on'],**b['rests_on']},view=a['view'],supposing=sorted({*a['supposing'],*b['supposing']}),left_out=sorted({*a['left_out'],*b['left_out']}),count=[a['count'][i]*b['count'][j] for i,j in rows] if ok else None)
def forget(a,keep):
    """Drop names nobody downstream will share. Do it too early and the name is listed in left_out."""
    k=[i for i,n in enumerate(a['names']) if n in keep]; sums={}
    for i,p in enumerate(a['possible']): q=''.join(p[j] for j in k); sums[q]=sums.get(q,0)+(a['count'][i] if a['count'] else 0)
    gone=[n for n in a['names'] if n not in keep and n in a['means']]
    return {**a,'names':[a['names'][i] for i in k],'possible':list(sums),'means':{n:d for n,d in a['means'].items() if n in keep},'left_out':sorted({*a['left_out'],*(a['means'][n] for n in gone)}),'count':list(sums.values()) if a['count'] else None}
def worlds(a): return [{n:c=='1' for n,c in zip(a['names'],p)} for p in a['possible']]
def verdict(got): return 'contradiction' if not got else 'open' if len(got)==2 else 'must' if True in got else 'ruled out'
def ask(a,f):
    """f takes one combination as a dictionary."""
    return verdict({bool(f(w)) for w in worlds(a)})
def settles(a,f):
    """For each shared name: the answer if it is seen to be true, and if it is seen to be false."""
    W=worlds(a); return {n:[verdict({bool(f(w)) for w in W if w[n]==v}) for v in(True,False)] for n in a['names']}
def chance(a,f):
    """The share of possibilities, all equally likely. None when it can't be known."""
    return None if not a['count'] else sum(c for w,c in zip(worlds(a),a['count']) if f(w))/sum(a['count'])
