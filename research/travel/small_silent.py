"""S1 and S2 against every possible missing report and withdrawal, and every value of every statement. python3 small_silent.py 2000 [first seed]"""
import collections,itertools,json,random,sys
from silent import Silent
from silence import Log
T=4
def case(r):
    rep=[(i,r.choice('ab'),r.randint(0,T),0,0) for i in range(r.randint(0,2))]; rep=[(i,x,t,r.randint(t,T+2),r.choice([0,0,1])) for i,x,t,_,_ in rep]; rev=[]
    for i,x,t,k,_ in rep:
        if r.random()<.4: d=r.randint(t,T); rev.append((i,d,r.randint(d,T+2),0))
    cl=[]
    for j in range(r.randint(3,9)): a=r.choice([0,0,r.randint(0,T)]); b=r.randint(a,T); k=r.randint(b,T+2); cl.append((j,r.choice('ab'),r.choice(['reports','reversals']),a,b,k,r.choice([None,None,None,r.randint(k,T+2)])))
    S={}
    for q in range(6,6+r.randint(1,3)): a=r.randint(0,T); S[q]=(r.choice([('a',),('a',),('b',),('a','b')]),a,r.randint(a,T))
    rows=[]; names=list(range(1,6))+list(S)
    for i in range(r.randint(3,10)): x,y=r.sample(names,2); rows.append((i,0,r.randint(0,T+2),r.choice([0,0,1]),*r.choice([(0,x),(x,0),(x,y),(x,y),(x,y),(y,r.choice(list(S))),(r.choice(list(S)),y)])))
    rows=[x for x in rows if x[4]!=x[5]]; revs=[(x[0],r.randint(x[2],T+2),0) for x in rows if r.random()<.15]
    return rep,rev,cl,S,rows,revs
def quiet(h,day,who,at):
    """Every combination of the silence statements that some completion of the record allows."""
    rep,rev,cl,S=h[:4]; see={x[0]:x for x in rep if x[3]<=day and x[4] in(0,who)}; stand=[]
    for c in cl:
        if c[5]>day or c[6] is not None and c[6]<=day: continue
        broke=any(x[1]==c[1] and c[3]<=x[2]<=c[4] and x[3]>c[5] for x in see.values()) if c[2]=='reports' else any(y[0] in see and see[y[0]][1]==c[1] and c[3]<=y[1]<=c[4] and c[5]<y[2]<=day for y in rev)
        if not broke: stand.append(c)
    sure=lambda x,kind,t:any(c[1]==x and c[2]==kind and c[3]<=t<=c[4] for c in stand); parts=[]
    for i,x in see.items():
        if x[2]>at: continue
        mine={y[1]:y[3] for y in rev if y[0]==i and y[1]<=at and y[2]<=day}; st=set()
        free=[d for d in range(x[2],at+1) if d not in mine and not sure(x[1],'reversals',d)]
        for pick in itertools.product((None,0,1),repeat=len(free)):
            m={**mine,**{d:v for d,v in zip(free,pick) if v is not None}}; st.add(m[max(m)] if m else 1)
        parts.append([(x[1],x[2],v) for v in st])
    for x in 'ab':
        for t in range(at+1):
            if not sure(x,'reports',t): parts.append([(x,t,0),(x,t,1)])
    have={frozenset()}
    for p in parts: have={h|({(x,t)} if v else set()) for h in have for x,t,v in p}
    return {tuple(not any(x in src and a<=t<=min(b,at) for x,t in h) for src,a,b in S.values()) for h in have}
def truth(h,day,who,V,target):
    S=list(h[3]); off={i for i,k,_ in h[5] if k<=day}; C=[(x[4],x[5]) for x in h[4] if x[2]<=day and x[3] in(0,who) and x[0] not in off]; got=set()
    for v in V:
        q=dict(zip(S,v))
        for bits in itertools.product((False,True),repeat=5):
            w={0:None,**dict(zip(range(1,6),bits)),**q}
            if all((a!=0 and not w[a]) or (b!=0 and w[b]) for a,b in C): got.add(w[target])
    return 'conflict' if not got else 'open' if len(got)==2 else 'must' if True in got else 'ruled out'
def run(count,start=0,linked=True):
    n=bad=e=badgap=unsafe=missed=0; K=collections.Counter(); D=collections.Counter()
    for seed in range(start,start+count):
        r=random.Random(seed); h=case(r); at=T; X=Silent(h[4],h[5],Log(h[0],h[1],h[2],[]),{0:h[3]},at); X.linked=linked; S=list(h[3])
        for _ in range(4):
            day=r.randint(0,T+2); who=r.choice([1,2]); t=r.choice([*range(1,6),*S]); V=quiet(h,day,who,at); w=truth(h,day,who,V,t); g,G=X.gaps(0,day,who,t); n+=1; K[w]+=1
            if g!=w:
                bad+=1; unsafe+=g!='open'
                if bad<3: print('first differences:',seed,day,who,t,'got',g,'want',w)
            elif w=='open':
                for q,(yes,no) in G.items():
                    i=S.index(q); a=truth(h,day,who,{v for v in V if v[i]},t); b=truth(h,day,who,{v for v in V if not v[i]},t); e+=1; badgap+=(yes,no)!=(a,b); D[f"settles {sum(x!='open' for x in(a,b))} of 2 outcomes"]+=1
                for q in S:
                    if q not in G and len({v[S.index(q)] for v in V})==2 and q!=t: i=S.index(q); missed+=any(truth(h,day,who,{v for v in V if v[i]==z},t)!='open' for z in(True,False))
    return dict(questions=n,wrong=bad,wrong_and_certain=unsafe,answers=dict(K),gap_entries=e,gap_wrong=badgap,gaps_it_should_have_named=missed,gaps=dict(D))
if __name__=='__main__':
    k=int(sys.argv[1]); z=int(sys.argv[2]) if sys.argv[2:] else 0; print('each gap independent',json.dumps(run(k,z,False))); a=run(k,z); print('shared parts respected',json.dumps(a)); sys.exit(bool(a['wrong']+a['gap_wrong']+a['gaps_it_should_have_named']))
