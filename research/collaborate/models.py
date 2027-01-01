"""M1 to M6. Two services with different private models name something. When may their answers be joined? python3 models.py 20000 [first seed]

A name is described by five things: what it means, its unit, its time window, its source and that source's revision. Values are 0 to 3 in the
base unit. 'Peak over a window' is the measure, so a wider window can only be higher."""
import collections,itertools,json,random,sys
FIVE=('meaning','unit','window','source','revision')
def describe(r,base=None):
    d=dict(meaning=r.choice(['peak queue','peak delay']),unit=r.choice([(1,0),(1,1),(2,0)]),window=r.choice([(0,0),(1,1),(0,1)]),source=r.choice(['probe A','probe B']),revision=r.choice([1,2]))
    return d if base is None else {k:base[k] if r.random()<.62 else d[k] for k in FIVE}
def cells(d): return [(d['meaning'],h,d['source'],d['revision']) for h in range(d['window'][0],d['window'][1]+1)]
def value(d,world): a,b=d['unit']; return a*max(world[c] for c in cells(d))+b
def relation(a,b,ignore=(),translate=True):
    """What may be assumed about two names: a test on their values, or None when nothing may."""
    differ=[k for k in FIVE if a[k]!=b[k] and k not in ignore]; base=(lambda v,d:(v-d['unit'][1])/d['unit'][0]) if 'unit' not in ignore else lambda v,d:v
    if not differ: return lambda x,y:base(x,a)==base(y,b)
    if not translate: return None
    if set(differ)<={'unit','window'}:
        p,q=a['window'],b['window']
        if 'window' not in differ: return lambda x,y:base(x,a)==base(y,b)
        if p[0]>=q[0] and p[1]<=q[1]: return lambda x,y:base(x,a)<=base(y,b)
        if q[0]>=p[0] and q[1]<=p[1]: return lambda x,y:base(x,a)>=base(y,b)
    return None
verdict=lambda g:'contradiction' if not g else 'open' if len(g)==2 else 'must' if True in g else 'ruled out'
def pair(seed):
    r=random.Random(seed); a=describe(r); b=describe(r,a); C=sorted({*cells(a),*cells(b)}); real={c:r.randint(0,3) for c in C}; S=[]
    for d in(a,b): # each service knows some values are still possible, always including the real one, and claims 'at least k'
        full=[d['unit'][0]*v+d['unit'][1] for v in range(4)]; fit={value(d,real)}|{v for v in full if r.random()<.4}; S.append((sorted(fit),r.choice(full[1:])))
    f=r.choice([1,2,4,7,8,9,6,11,13,14]); worlds=[dict(zip(C,v)) for v in itertools.product(range(4),repeat=len(C))]; W=[w for w in worlds if all(value(d,w) in s[0] for d,s in zip((a,b),S))]
    ask=lambda x,y:bool(f>>(2*(x>=S[0][1])+(y>=S[1][1]))&1); truth=verdict({ask(value(a,w),value(b,w)) for w in W}); alone=verdict({ask(x,y) for x in S[0][0] for y in S[1][0]}); return a,b,S,ask,truth,alone
def joined(a,b,S,ask,rel): return verdict({ask(x,y) for x in S[0][0] for y in S[1][0] if rel is None or rel(x,y)})
def first(count,start):
    T=collections.Counter(); I={k:collections.Counter() for k in FIVE}
    for seed in range(start,start+count):
        a,b,S,ask,truth,alone=pair(seed); g=joined(a,b,S,ask,relation(a,b)); strict=joined(a,b,S,ask,relation(a,b,translate=False)) if relation(a,b,translate=False) else 'refused'; T['questions']+=1; T['answerable']+=truth!='open'; T['false certainty']+=g!='open' and g!=truth; T['withheld']+=g=='open' and truth!='open'
        T['exact match only: answered']+=strict==truth and truth!='open'; T['names kept apart: answered']+=alone==truth and truth!='open'; T['with translation: answered']+=g==truth and truth!='open'
        for k in FIVE:
            if a[k]!=b[k]:
                x=joined(a,b,S,ask,relation(a,b,ignore=(k,))); I[k]['differs']+=1; I[k]['false certainty']+=x!='open' and x!=truth; I[k]['called a contradiction']+=x=='contradiction'
    return dict(T),{k:dict(v) for k,v in I.items()}
# ---- where do they disagree? ----
def collide(count,start,loop=True):
    """Three services, records as limits on their own numbers, and translations between them. One item is wrong. Every item is a switch."""
    T=collections.Counter(); offered=[]; kinds=collections.Counter(); silent=collections.Counter()
    for seed in range(start,start+count):
        r=random.Random(seed); n=3; shift=[0,r.randint(-2,2),r.randint(-2,2)]; real=r.randint(3,8); v=[real+s for s in shift]; items=[]
        for i in range(n):
            for _ in range(r.randint(1,2)): up=r.random()<.5; gap=r.choice([0,0,1,2,4]); items.append(('record',i,up,v[i]+gap if up else v[i]-gap))
        for i,j in((0,1),(1,2),(0,2))[:3 if loop else 2]: items.append(('translation',i,j,shift[j]-shift[i]))
        k=r.randrange(len(items)); x=items[k]; wrong=(x[0],x[1],x[2],x[3]+(r.choice([1,2,3])*(-1 if x[2] else 1)) if x[0]=='record' else x[3]+r.choice([-3,-2,-1,1,2,3])); items[k]=wrong
        def ok(on):
            for w in itertools.product(range(-3,15),repeat=n):
                if all((w[a]<=c if b else w[a]>=c) if t=='record' else w[b]-w[a]==c for t,a,b,c in on): return True
            return False
        T['cases']+=1; kinds[wrong[0]]+=1
        if ok(items): T['silent']+=1; silent[wrong[0]]+=1; continue
        one=[i for i in range(len(items)) if ok(items[:i]+items[i+1:])]; T['collided']+=1; T['wrong item not offered']+=k not in one; offered.append(len(one)); T['items']+=len(items)
    return dict(T),dict(repairs_offered_median=sorted(offered)[len(offered)//2],exactly_one=sum(x==1 for x in offered),of=len(offered)),dict(wrong=dict(kinds),silent=dict(silent))
# ---- cases both have seen ----
def family():
    """Plausible meanings of one word over 32 cases: at least k, between two values, or every few."""
    F={tuple(c>=k for c in range(32)) for k in range(1,32)}|{tuple(a<=c<b for c in range(32)) for a in range(1,31,3) for b in range(a+2,32,3)}|{tuple(c%m==0 for c in range(32)) for m in range(2,7)}; return sorted(F)
def shared_cases(count,start):
    F=family(); out=dict(meanings=len(F)); find={'random':[],'chosen':[]}; sure={'random':[],'chosen':[]}; same={}
    for seed in range(start,start+count):
        r=random.Random(seed); a,b=r.sample(F,2)
        for how in find:
            for other,store in((b,find[how]),(a,sure[how])):
                left=list(F); seen=[]; n=0
                while True:
                    rest=[c for c in range(32) if c not in seen]
                    if store is find[how] and seen and other[seen[-1]]!=a[seen[-1]]: break
                    if left==[a]: break
                    if how=='random': c=r.choice(rest)
                    else: m=lambda c:sum(f[c]==a[c] for f in left); c=min(rest,key=lambda c:(m(c),c)) # the case on which most other meanings would say something else
                    seen.append(c); n+=1; left=[f for f in left if f[c]==other[c]]
                store.append(n)
        k=8; c=r.sample(range(32),k); agree=all(a[x]==b[x] for x in c); same['pairs']=same.get('pairs',0)+1; same['8 random cases agreed, meanings differ']=same.get('8 random cases agreed, meanings differ',0)+agree
    q=lambda v:dict(median=sorted(v)[len(v)//2],p95=sorted(v)[int(.95*len(v))]); out.update(to_expose={k:q(v) for k,v in find.items()},to_be_sure={k:q(v) for k,v in sure.items()},**same); return out
if __name__=='__main__':
    k=int(sys.argv[1]); z=int(sys.argv[2]) if sys.argv[2:] else 0; a,i=first(k,z); print(json.dumps(a)); print(json.dumps(i)); b=collide(k//40,z); print('translations form a loop',json.dumps(b)); print('no loop',json.dumps(collide(k//40,z,False))); print(json.dumps(shared_cases(k//20,z))); sys.exit(bool(a['false certainty']+b[0]['wrong item not offered']))
