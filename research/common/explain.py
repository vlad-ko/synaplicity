"""Are the reasons true? Every explanation is checked by listing worlds. Also: does the engine depend on any word in the domains? python3 explain.py 150"""
import glob,json,random,re,sys
from kernel import Listed,facts,refs
from symbolic import Symbolic
import vary
n=dict(example=0,counterexample=0,evidence=0,conflict=0,knowledge=0); bad=[]
def holds(m,q,u):
    """One world, checked by listing it among all the others, since knowledge depends on them."""
    L=Listed(m); ch=q.get('change'); ws=list(L.worlds(ch)); at=[w[0]==u for w in ws].index(True); ok=all(L.truth(f,[(x,a,a) for x,a,_ in ws])[at] for _,f in facts(L.model,q)); return ok,bool(L.truth(q['ask'],ws)[at])
def test(m,q):
    r=Symbolic(m).answer(q,True); a=r['answer']; L=Listed(m)
    if a=='open':
        for k,want in(('example',True),('counterexample',False)):
            n[k]+=1
            if holds(m,q,r[k])!=(True,want): bad.append((k,q))
    elif a in('must','ruled out'):
        n['example']+=1; n['evidence']+=1
        if holds(m,q,r['example'])!=(True,a=='must'): bad.append(('example',q))
        if L.answer({**q,'evidence':r['rests_on']['evidence'],'known':None})['answer']!=a: bad.append(('rests on',q,r['rests_on']))
    elif a=='contradiction':
        n['conflict']+=1
        if L.answer({**q,'evidence':r['conflict']['evidence'],'known':None})['answer']!='contradiction': bad.append(('conflict',q,r['conflict']))
    else: return
    n['knowledge']+='knows' in str(q['ask'])
words=set()
def rename(x,new):
    if isinstance(x,list): return [rename(y,new) if i or not isinstance(y,str) else y for i,y in enumerate(x)] if x and x[0] in KEY else [rename(y,new) for y in x]
    if isinstance(x,dict): return {rename(k,new):rename(v,new) for k,v in x.items()}
    if isinstance(x,str): a=re.match(r'(~?)([^@]*)(@.*)?$',x); return a[1]+new.get(a[2],a[2])+(a[3] or '')
    return x
KEY={'if','and','or','not','=','<','<=','+','-','*','min','max','count','was','word','knows'}
same=total=0
for f in sorted(glob.glob('domains/*.json')):
    d=json.load(open(f)); names=[*d['unknowns'],*d['rules'],*d.get('sees',{}),*d.get('evidence',{})]; new={x:f'n{i}' for i,x in enumerate(random.Random(7).sample(sorted(set(names)),len(set(names))))}; assert not set(names)&(KEY|{'says','known','from','set','ask','evidence','change','least','name','range','mode','bool'}),names
    plain={k:rename(d.get(k,{}),new) for k in('unknowns','start','rules','sees','evidence')}; plain['steps']=d.get('steps',0)
    from kernel import ask
    for q in d['questions']:
        if 'least' not in q: test(d,q)
        q2={k:rename(q[k],new) for k in('ask','change','least') if k in q}; q2['evidence']=[new[x] for x in q.get('evidence',[])]
        if 'known' in q: q2['known']=q['known']
        total+=1; same+=ask(Symbolic(plain),q2)['answer']==q['expect']
for seed in range(int(sys.argv[1])):
    m,qs=vary.model(seed)
    for q in qs: test(m,q)
print('ok' if not bad else 'BAD',n,'explanations wrong:',len(bad)); [print(b) for b in bad[:4]]
print(f'{same} of {total} answers are the same after every name in the domains is replaced by a meaningless one')
sys.exit(bool(bad) or same!=total)
