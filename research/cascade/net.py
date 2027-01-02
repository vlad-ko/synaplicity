"""K1, K3 to K5, C1, C2, H1, H2, R1 to R3. Thousands of services. python3 net.py <first seed> [results file]
'Unsettled' is the share of ALL statements that could still change. 'Damage' is how much more of it there is than with nobody late.
'Collapse' means fewer than half of all statements are settled. Fixed here, before any fresh seed."""
import collections,json,random,statistics as S,sys,time
from concurrent.futures import ProcessPoolExecutor as P
from whole import *
def world(seed,n=5000,rest=.7,groups=0,inside=.9,hubs=False,reasons=1,object_=.3,fire=.1,need=.6,facts=.3,either=False,order=False):
    """Each service says two things. Each thing rests on 'rest' others on average. groups: services per cluster. hubs: a few are relied on far more.
    facts: at least this share rest on nothing. None: as in #88, where no facts are left once rest passes one. either: 'one or the other, but not both'. order: no circles."""
    r=random.Random(seed); N=2*n; w=None
    if hubs: w=[(i+1)**-.6 for i in range(N)]; r.shuffle(w); cum=[]; t=0; [cum.append(t:=t+x) for x in w]
    def pick(i):
        while True:
            if order: return r.randrange(i)
            if groups and r.random()<inside: a=i//(2*groups)*2*groups; x=r.randrange(a,min(N,a+2*groups))
            elif hubs: x=r.choices(range(N),cum_weights=cum)[0]
            else: x=r.randrange(N)
            if x!=i: return x
    R=[]; own=[]
    f=0 if facts is None else max(facts,1-rest); each=rest/(1-f) if f<1 else 0
    for i in range(N):
        plain=facts is not None and (r.random()<f or i<3)
        for _ in range(reasons):
            use=[] if plain else list(dict.fromkeys(pick(i) for _ in range(int(each)+(r.random()<each%1))))
            if either and len(use)==2:
                x,y=use; R+=[((i,),(x,),(y,)),((i,),(y,),(x,))]; own+=[i//2]*2; continue
            a=[u for u in use if r.random()<need]; R.append(((i,),tuple(a),tuple(u for u in use if u not in a))); own.append(i//2)
    may={}
    for s in range(n):
        if r.random()<object_:
            x,y=(r.randrange(N),r.randrange(N)) if order else (pick(2*s),pick(2*s))
            if x!=y: may[s]=((CLASH,),(x,y),()); 
            if x!=y and r.random()<fire: R.append(may[s]); own.append(s)
    return dict(R=R,own=own,may=may,n=n,N=N)
def look(W,late):
    """One pass. A late service may withdraw or replace what it sent, or object where it is allowed to."""
    late=set(late); R=list(W['R']); M=[o in late for o in W['own']]
    R+=[((h,),(x,),()) for (h,),a,u in W['R'] if h!=CLASH and h//2 in late for x in(*a,*u)] # a new record may rest on anything its service may read, and drag that into a dispute
    for s in late: R+=[((2*s,),(),()),((2*s+1,),(),())]
    M+=[True]*(len(R)-len(M))
    for s in late:
        if s in W['may']: R.append(W['may'][s]); M.append(True)
    return Whole(R,M)
def open_(W,late): w=look(W,late); return [i for i in range(W['N']) if w.says(i) is None]
def some(seed,W,share): return random.Random(seed+77).sample(range(W['n']),int(W['n']*share))
def damage(seed,late=.01,**k):
    W=world(seed,**k); a=len(open_(W,())); b=len(open_(W,some(seed,W,late))); return a/W['N'],b/W['N']
def spread(seed,rest,n=5000,tries=1500,**k):
    """K3. Force one statement to the other answer. How many of those resting on it flip, and how far does it go in the end?"""
    W=world(seed,n,rest,object_=0,**k); w=Whole(W['R'],[False]*len(W['R'])); ok=[i for i in range(W['N']) if w.says(i)]; r=random.Random(seed+5); v={i:w.says(i)=='follows' for i in ok}; use=collections.defaultdict(set); rule=collections.defaultdict(list); [rule[h[0]].append((a,u)) for h,a,u in W['R']]
    for (h,),a,u in W['R']:
        for x in(*a,*u): use[x].add(h)
    def val(y,v): return any(all(v.get(x,False) for x in a) and not any(v.get(x,False) for x in u) for a,u in rule[y])
    direct=total=edges=0; worst=0; sizes=[]
    tries=min(tries,len(ok))
    for x in r.sample(ok,tries):
        d=dict([(x,not v[x])]); get=lambda z:d.get(z,v.get(z,False)); edges+=len(use[x]); todo=collections.deque(use[x]); first=True; count=0
        class V:
            get=staticmethod(lambda z,_=False:d.get(z,v.get(z,False)))
        direct+=sum(val(y,V)!=v[y] for y in use[x] if y in v and y!=x); steps=0
        while todo and steps<200000:
            y=todo.popleft(); steps+=1
            if y==x or y not in v: continue
            new=val(y,V)
            if new!=V.get(y): d[y]=new; todo.extend(use[y])
        sizes.append(sum(d[z]!=v[z] for z in d))
    lam=direct/tries; return dict(rest=rest,links=round(edges/tries,2),flips=round(lam,3),spread=round(S.mean(sizes),2),predicted=round(1/(1-lam),2) if lam<1 else None,largest=max(sizes))
def k1(seed,rest):
    """#88's own world and its own tables, everything read in one pass."""
    import importlib.util; sp=importlib.util.spec_from_file_location('s88',here+'/../scope/scale.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    D,st=m.world(random.Random(seed),5000,0,.3,0,.01,rest); D.ready(1); t=time.perf_counter(); w=from_desk(D,1); t=time.perf_counter()-t; ok=sum(w.says(x) is not None for x in st); return dict(rest=rest,settled=round(ok/len(st),3),follows=round(sum(w.says(x)=='follows' for x in st)/len(st),3),seconds=round(t,2),rounds=w.rounds)
def scope(name):
    import importlib.util; sp=importlib.util.spec_from_file_location('scope_'+name,here+'/../scope/'+name+'.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
def r3(seed,rest,q=150):
    """The same fair world, through #88's own grants and records, answered by both."""
    from grants import Desk,shape
    W=world(seed,rest=rest); late=set(some(seed,W,.01)); D=Desk(['root'],{f'S{i}' for i in range(W['n'])}); c=collections.Counter(); t=lambda x:f's{x}'
    def say(w,i,b): c[w]+=1; D.hear((w,c[w],1,i,b,True))
    for k,((h,),a,u) in enumerate(W['R']):
        w=f"S{W['own'][k]}"
        if h!=CLASH: say('root',f'g{k}',('grant',w,shape('say',t(h),(),map(t,(*a,*u))),False,0,9)); say(w,f'r{k}',('rule',([t(h)],list(map(t,a)),list(map(t,u)))))
        else: say(w,f'r{k}',('rule',(['clash'],list(map(t,a)),[])))
    for s,(_,two,_) in W['may'].items(): say('root',f'o{s}',('grant',f'S{s}',shape('forbid',None,tuple(map(t,two))),False,0,9))
    for s in range(W['n']):
        if s not in late: say(f'S{s}',None,None)
    say('root',None,None); D.ready(1); T=time.perf_counter(); w=from_desk(D,1); T=time.perf_counter()-T; mine=[w.says(t(x)) for x in range(W['N'])]; short=look(W,late); pick=random.Random(seed+3).sample(range(W['N']),q); old=[]; A=collections.Counter(); t0=time.perf_counter()
    for x in pick: a=D.ask(t(x),1,300); old.append(a['standing']=='settled' and a['answer'] in('must','open','ruled out')); A[a['standing'],a['answer']]+=1
    return dict(rest=rest,one_pass_settles_of_all=round(sum(m is not None for m in mine)/W['N'],3),one_pass_seconds=round(T,2),same_as_short_form=all(short.says(x)==m for x,m in enumerate(mine)),one_pass_of_sample=round(sum(mine[x] is not None for x in pick)/q,3),settled_by_88=round(sum(old)/q,3),settled_by_88_only=sum(o and mine[x] is None for o,x in zip(old,pick)),seconds_each_88=round((time.perf_counter()-t0)/q,2),answers_88={' '.join(k):v for k,v in A.items()})
def hubs(seed,which):
    W=world(seed,rest=1.2,hubs=which); base=len(open_(W,())); x=[len(open_(W,random.Random(seed*100+k).sample(range(W['n']),50)))-base for k in range(30)]; return dict(hubs=which,average=round(S.mean(x)/W['N'],4),worst=round(max(x)/W['N'],4))
def ask(seed,which):
    """H2. A fifth of services late. Hear from a tenth of them. How much settles?"""
    W=world(seed,rest=1.2,hubs=which); late=some(seed,W,.2); before=open_(W,late); k=len(late)//10; r=random.Random(seed+9); uses=collections.Counter(x//2 for h,a,u in W['R'] for x in(*a,*u)); rule=collections.defaultdict(list); L=set(late); U=set(before)
    for h,a,u in W['R']: rule[h[0]]+=[*a,*u]
    def walk():
        while True:
            x=r.choice(before)
            for _ in range(50):
                if x//2 in L: return x//2
                y=[z for z in rule[x] if z in U]
                if not y: break
                x=r.choice(y)
    near=set()
    while len(near)<k: near.add(walk())
    gain=lambda heard:len(before)-len(open_(W,L-set(heard))); return dict(hubs=which,unsettled=len(before),random=gain(r.sample(late,k)),most_relied_on=gain(sorted(late,key=lambda s:-uses[s])[:k]),what_an_answer_rests_on=gain(near))
def many(f,jobs,p): return list(p.map(f,*zip(*jobs)))
def dam(seed,k): return damage(seed,**k)
def one_cluster(seed,rest):
    W=world(seed,rest=rest,groups=50); base=len(open_(W,())); k=random.Random(seed).randrange(100); c=len(open_(W,range(50*k,50*k+50)))-base; s=len(open_(W,some(seed,W,.01)))-base; F=world(seed,rest=rest); f=len(open_(F,some(seed,F,.01)))-len(open_(F,())); return c/W['N'],s/W['N'],f/F['N']
def main(z,path):
    O={}; D1=(.7,.9,1.2,1.6,2,3,4,6)
    def put(k,v): O[k]=v; print(k,json.dumps(v),flush=True); path and json.dump(O,open(path,'w'),indent=1)
    avg=lambda X:[round(S.mean(c),4) for c in zip(*X)]; go=lambda k,m=4:avg(many(dam,[(z+i,k) for i in range(m)],p))
    with P(2) as p:
        put("K1, #88's world",many(k1,[(z,.7),(z,1.2),(z+1,1.2)],p))
        put("K4, #88's world [nobody late, 1% late]",{d:go(dict(rest=d,facts=None)) for d in(.7,.9,1.2,1.6,2,3,4,6)})
        put('R1 [nobody late, 1% late]',{f'{d}, {n} services':go(dict(rest=d,n=n)) for n in(2000,10000) for d in D1})
        put('R1, no circles',{d:go(dict(rest=d,order=True)) for d in D1})
        put('R1, 5% and 20% late',{d:[go(dict(rest=d,late=l)) for l in(.05,.2)] for d in D1})
        put('R2 one or the other',{f'{d}, {n} services':go(dict(rest=d,n=n,either=True,order=True,facts=.1,object_=0)) for n in(2000,10000) for d in(.5,.7,.9,1.1,1.3,1.5,1.7)})
        put('R2, same links, our usual rules',{d:go(dict(rest=d,order=True,facts=.1,object_=0)) for d in(.5,.7,.9,1.1,1.3,1.5,1.7)})
        put('R3',many(r3,[(z,1.2),(z+1,1.2),(z,2)],p))
        put('K3',many(spread,[(z+i,d) for i,d in enumerate((.3,.5,.7,.9,1.2,2,3))],p))
        put('K3, one or the other',[spread(z+i,d,tries=400,either=True,order=True,facts=.1) for i,d in enumerate((.5,.7,.9))])
        put('K5 [one reason, two reasons]',{d:[go(dict(rest=d,reasons=k),6) for k in(1,2)] for d in(.7,1.2,2)})
        put('C1 [spread out, clustered]',{d:[go(dict(rest=d,groups=g),10) for g in(0,50)] for d in(.3,.7,1.2,2)})
        put('C2 damage [late together, late scattered, no clusters]',{d:avg(many(one_cluster,[(z+i,d) for i in range(10)],p)) for d in(.7,1.2,2)})
        put('H1',many(hubs,[(z+i,h) for h in(False,True) for i in range(4)],p))
        put('H2',many(ask,[(z+i,h) for h in(False,True) for i in range(4)],p))
if __name__=='__main__': main(int(sys.argv[1]),sys.argv[2] if sys.argv[2:] else None)
