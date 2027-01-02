"""G4, G5, X1, X3, C1, C2, T1 to T3. python3 study.py quick|full seed [results file]"""
import collections,itertools,json,os,random,sys,time
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../collaborate',here+'/../planner']
from relate import *
from attempt import attempt
out={}
def put(k,v): out[k]=v; print(k,json.dumps(v),flush=True)
ms=lambda t:round(1000*(time.perf_counter()-t),2); mid=lambda v:round(sorted(v)[len(v)//2],2)
def timeline(r,n,m,size,tests=.1,choices=0):
    """A consistent world of n quantities. 'size' stretches every number, so it changes how many values are possible and nothing else."""
    v=[r.randrange(1000) for _ in range(n)]; R=[]; near=lambda a:max(0,min(n-1,a+r.randint(-60,60)))
    for i in range(m):
        a=r.randrange(n); b=near(a)
        while b==a: b=near(a)
        c=(v[a]-v[b]+r.choice([0,1,5,40,300]))*size; z=r.random()
        if z<tests: d=near(a); e=near(d); R.append(([f's{r.randrange(n//4)}'],[(f'q{a}',f'q{b}',c)] if d==e else [(f'q{a}',f'q{b}',c),(f'q{d}',f'q{e}',(v[d]-v[e]+r.choice([-5,0,5,300]))*size)],(),f'w{i}'))
        else: R.append(([(f'q{a}',f'q{b}',c)],[] if r.random()<.9 else [f's{r.randrange(n//4)}'],(),f'w{i}'))
    for i in range(choices): a=r.randrange(n); b=near(a); R.append(([('!=',f'q{a}',f'q{b}',(v[a]-v[b]+1)*size)],[],(),f'z{i}')) if a!=b else None
    Q=[]
    for _ in range(12): a=r.randrange(n); b=near(a); b=b if b!=a else (a+1)%n; Q.append((f'q{a}',f'q{b}',(v[a]-v[b]+r.choice([0,5,40,100,300]))*size))
    return Rules(R),Q
def relations(seed,n,m,size,who,choices=0):
    from check import Zx
    R,Q=timeline(random.Random(seed),n,m,size,choices=choices); on=None; t=time.perf_counter(); E=Question(R,'solver',exact=Zx) if who=='z3' else Question(R,who); T=[]; A=[]
    for q in Q: t=time.perf_counter(); A.append(E.ask_parts([q],on)); T.append(1000*(time.perf_counter()-t))
    return dict(median_ms=mid(T),first_ms=round(T[0],1),answers=A,used=E.used)
def g45(seed,full):
    for size in(1,1000,10**6): put(f'G4 stretch {size}',{w:attempt(relations,seed,300,900,size,w,seconds=60,memory=3<<30)['verdict'] for w in('both','solver','z3')})
    for n,m in(((1000,3000),(10000,30000)) if full else((1000,3000),)):
        a={w:(lambda x:x['verdict'] or dict(stopped=x['error']))(attempt(relations,seed,n,m,1,w,seconds=100,memory=4<<30)) for w in('both','z3')}; a['same answers']=a['both'].get('answers')==a['z3'].get('answers') if 'answers' in a['z3'] and 'answers' in a['both'] else None; [x.pop('answers',None) for x in a.values() if isinstance(x,dict)]; put(f'G5 {n} quantities, {m} relations',a)
    for k in(20,200): a={w:(lambda x:x['verdict'] or dict(stopped=x['error']))(attempt(relations,seed,300,900,1,w,k,seconds=40,memory=3<<30)) for w in('both','z3')}; put(f'either-or {k}',a)
def layers(seed,n):
    """Each statement holds unless the one below does. Some also need a record."""
    r=random.Random(seed); R=[]
    for i in range(n): R.append(([f's{i}'],[f'e{i}'],[f's{i-1}'] if i else [],None)); R.append(([f'e{i}'],[],[],f'w{i}'))
    R=Rules(R); Q=Question(R); on={f'w{i}' for i in range(n)}; T=[]; bad=0
    def truth(on):
        x=False
        for i in range(n): x=f'w{i}' in on and not x
        return x
    for _ in range(4): w=f'w{r.randrange(n)}'; on^={w}; t=time.perf_counter(); a=Q.ask(f's{n-1}',on); T.append(ms(t)); bad+=(a=='must')!=truth(on)
    return dict(ms=mid(T),wrong=bad)
def onepass(count,seed):
    """#79's one-pass method for 'what can't this survive without', with exceptions around."""
    from reasons import Reasons
    n=wrong=miss=extra=plain=0
    for s in range(seed,seed+count):
        r=random.Random(s); rules=[]; P=[f's{i}' for i in range(6)]
        for i,p in enumerate(P):
            for _ in range(r.randint(1,2)): rules.append(([p],[f'e{r.randrange(6)}']+([r.choice(P[:i])] if i and r.random()<.5 else []),[r.choice(P[:i])] if i and r.random()<.6 else [],None))
        rules+=[([f'e{i}'],[],[],f'w{i}') for i in range(6)]; R=Rules(rules); Q=Question(R); on={f'w{i}' for i in range(6) if r.random()<.85}; g=r.choice(P[2:])
        if Q.ask(g,on)!='must': continue
        act,_=Q.applies(on); a=Reasons([(R.rules[i][0][0],R.rules[i][1] or (R.switch[i],)) for i in act]).without(g,on); want={w for w in on if Q.ask(g,on-{w})!='must'}; n+=1; a=set(a); wrong+=a!=want; miss+=bool(want-a); extra+=bool(a-want); rest=[x for x in rules if not x[2]]
    return dict(conclusions=n,wrong=wrong,missed_one=miss,named_one_too_many=extra)
def accounts(count,seed):
    T=collections.Counter(); size=collections.Counter()
    for s in range(seed,seed+count):
        r=random.Random(s); n=r.randint(3,7); names=['a','b','c','d']; rules=[]
        for i in range(n): x,y=r.sample(names,2); rules.append(([(x,y,r.randint(-3,3))] if r.random()<.8 else [('!=',x,y,r.randint(-1,1))],[],[],f'w{i}'))
        W=[x[3] for x in rules]; R=Rules(rules); Q=Question(R); got,fixes=Q.conflicts(W); feas={}
        def ok(c): # separate: Floyd-Warshall on every way of taking the 'not equal's
            for pick in itertools.product((0,1),repeat=sum(1 for i in c if rules[i][0][0][0]=='!=')):
                D={(x,y):0 if x==y else 1e9 for x in names for y in names}; p=iter(pick)
                for i in c:
                    h=rules[i][0][0]
                    if h[0]=='!=': h=(h[1],h[2],h[3]-1) if next(p) else (h[2],h[1],-h[3]-1)
                    D[h[1],h[0]]=min(D[h[1],h[0]],h[2])
                for k in names:
                    for x in names:
                        for y in names: D[x,y]=min(D[x,y],D[x,k]+D[k,y])
                if all(D[x,x]>=0 for x in names): return True
            return False
        want=[]
        for k in range(1,n+1):
            for c in itertools.combinations(range(n),k):
                if not any(set(w)<=set(c) for w in want) and not ok(c): want.append(c)
        T['cases']+=1; T['wrong']+=sorted(map(tuple,got))!=sorted(tuple(W[i] for i in c) for c in want); T['not smallest first']+=[len(x) for x in got]!=sorted(len(x) for x in got)
        if want: T['conflicting']+=1; T['no pair shows it']+=min(map(len,want))>2; size[min(map(len,want))]+=1
    return dict(T,smallest=dict(sorted(size.items())))
def harder(count,seed):
    """Conflicts with conditions, statements and clashes, against listing every world for every subset."""
    from check import case,worlds
    T=collections.Counter()
    for s in range(seed,seed+count):
        r=random.Random(s); rules=case(r,False)[:7]; W=[x[3] for x in rules]; got,_=Question(Rules(rules)).conflicts(W); want=[]
        for k in range(1,len(W)+1):
            for c in itertools.combinations(range(len(W)),k):
                if not any(set(w)<=set(c) for w in want) and not worlds([rules[i] for i in c]).any(): want.append(c)
        T['cases']+=1; T['wrong']+=sorted(map(tuple,got))!=sorted(tuple(W[i] for i in c) for c in want); T['conflicting']+=bool(want); T['no pair shows it']+=bool(want) and min(map(len,want))>2
    return dict(T)
def many(seed,n,length):
    """n accounts, consistent but for one long loop."""
    r=random.Random(seed); v=[r.randrange(1000) for _ in range(n)]; rules=[]
    for i in range(n): a,b=r.sample(range(n),2); rules.append(([(f'q{a}',f'q{b}',v[a]-v[b]+r.choice([200,500,900]))],[],[],f'w{i}'))
    L=r.sample(range(n),length)
    for k,(a,b) in enumerate(zip(L,L[1:]+L[:1])): rules.append(([(f'q{a}',f'q{b}',v[a]-v[b]-(k==0))],[],[],f'loop{k}'))
    R=Rules(rules); Q=Question(R); W=[x[3] for x in rules]; t=time.perf_counter(); F=Fast(R,range(len(R.rules))); one=ms(t); named=sorted({R.switch[i] for i in F.bad}); t=time.perf_counter(); c,_=Q.conflicts(W,smallest=True); return dict(accounts=len(W),any_conflict_ms=one,its_size=len(named),smallest_ms=ms(t),smallest=len(c[0]))
def views():
    o={}
    for k in(2,10,100,1000): 
        R=Rules([([f'x{i} = {c}'],[],[],f'{c} for {i}') for i in range(k) for c in(1,2)]); Q=Question(R); t=time.perf_counter(); c,f=Q.conflicts([x for x in R.switch if x]); o[k]=dict(conflicts=len(c),coherent_views=f'2^{k}',ms=ms(t))
    return o
def translations(count,seed):
    """Two services, each with its own names. A translation joins them. Both records stay when it goes."""
    T=collections.Counter()
    from check import brute
    for s in range(seed,seed+count):
        r=random.Random(s); A=[([f'a {r.choice(["<=",">=","="])} {r.randint(0,3)}'],[],[],'A1'),(['p'],[f'a {r.choice(["<=",">="])} {r.randint(0,3)}'],[],None)]; B=[([f'b {r.choice(["<=",">=","="])} {r.randint(0,3)}'],[],[],'B1'),(['q'],[f'b {r.choice(["<=",">="])} {r.randint(0,3)}'],['r'],None),(['r'],[],[],'B2')]; k=r.randint(0,2); J=[([f'b = a + {k}'],[],[],'T'),([f'b = a + {k+1}'],[],[],'T2')]; R=Rules(A+B+J); Q=Question(R); own=Question(Rules(A)),Question(Rules(B)); base={'A1','B1'}|({'B2'} if r.random()<.4 else set())
        for q,o in(('p',0),(f'a <= {r.randint(0,3)}',0),('q',1),(f'b >= {r.randint(0,3)}',1),(f'a < b',None)):
            j=Q.ask(q,base|{'T'}); w=Q.ask(q,base); j2=Q.ask(q,base|{'T2'}); T['asked']+=1; T['wrong']+=(j!=brute(A+B+J,base|{'T'},q))+(w!=brute(A+B+J,base,q))+(j2!=brute(A+B+J,base|{'T2'},q))
            if o is not None: T['own asked']+=1; T['own conclusion moved']+=w!=own[o].ask(q,base); T['joint differs from own']+=j!=w
            T['the other translation says otherwise']+=j!=j2
    return dict(T)
def public(count,seed):
    T=collections.Counter(); size={}
    for s in range(seed,seed+count):
        r=random.Random(s); sides=[]; pub=[f'P{i}' for i in range(r.randint(2,4))]; val={p:r.randrange(20) for p in pub}
        for k in range(r.randint(2,3)):
            V={**{p:v+r.choice([0,0,0,0,1,-1]) for p,v in val.items()},**{f'{k}x{i}':r.randrange(20) for i in range(r.randint(3,8))}}; N=list(V); sides.append([([(a,b,V[a]-V[b]+r.choice([0,0,0,1,3]))],[],[],None) for a,b in(r.sample(N,2) for _ in range(len(N)*2))])
        L=[limits(Rules(x),range(len(x)),pub) for x in sides]; whole=Rules([y for x in sides for y in x]); W=limits(whole,range(len(whole.rules)),pub); T['cases']+=1
        if any(l is None for l in L): T['one side contradicts itself']+=1; T['wrong']+=W is not None; continue
        J=Rules([([t],[],[],None) for l in L for t in l]); G=limits(J,range(len(J.rules)),pub); T['joint contradiction']+=W is None; T['wrong']+=(G is None)!=(W is None) or W is not None and sorted(G)!=sorted(W)
    for private in(10,100,1000,10000): r=random.Random(seed); N=['P0','P1','P2','P3']+[f'x{i}' for i in range(private)]; v={n:r.randrange(1000) for n in N}; R=Rules([([(a,b,v[a]-v[b]+r.randrange(50))],[],[],None) for a,b in(r.sample(N,2) for _ in range(4*len(N)))]); t=time.perf_counter(); l=limits(R,range(len(R.rules)),N[:4]); size[private]=dict(limits=len(l),bytes=len(json.dumps(l)),ms=ms(t))
    return dict(T),size
def scaled(count,seed):
    T=collections.Counter()
    for s in range(seed,seed+count):
        r=random.Random(s); R=Rules([([f'minutes = 60 * hours'],[],[],'T'),([f'hours = {r.randint(1,3)}'],[],[],'A'),([f'minutes <= {r.randint(0,200)}'],[],[],'B')]); Q=Question(R); T['handed over']+=Q.ask('minutes <= 100',{'T','A','B'})=='beyond this engine'; T['asked']+=1; T['still answers without it']+=Q.ask('hours <= 3',{'A','B'})=='must'
    return dict(T)
def same_as_79(count,seed):
    from explore import layered
    T=collections.Counter()
    for s in range(seed,seed+count):
        r=random.Random(s); R,E,S=layered(r,r.randint(1,5),r.randint(1,4),r.randint(3,8),loops=.3); on=[e for e in E if r.random()<.75]; A=Rules([([R.name[h]],[R.name[x] for x in b],[],None) for h,b in zip(R.head,R.body)]+[([e],[],[],'w '+e) for e in E]); Q=Question(A); g=r.choice(S[-1]); T['asked']+=1; T['differs']+=(Q.ask(g,{'w '+e for e in on})=='must')!=R.holds(g,on); T['handed over']+=Q.used['solver']
    return dict(T)
if __name__=='__main__':
    full=sys.argv[1]=='full'; z=int(sys.argv[2]); k=3000 if full else 300
    put('X3 one pass with exceptions',onepass(k,z)); put('C1 accounts',accounts(k//2,z)); put('C1 with conditions',harder(k//10,z)); put('C2 views',views()); put('T1 translations',translations(k//10,z)); a,b=public(k,z); put('T2 public limits',a); put('T2 size',b); put('T3 scaled',scaled(k//10,z)); put('I1 against #79',same_as_79(k,z))
    for n in(100,1000): x=attempt(layers,z,n,seconds=100,memory=3<<30); put(f'X1 {n} layers of exceptions',x['verdict'] or x['error'])
    for n,l in((100,5),(1000,7)): x=attempt(many,z,n,l,seconds=60,memory=3<<30); put(f'C1 {n} accounts',x['verdict'] or x['error'])
    g45(z,full)
    if sys.argv[3:]: json.dump(out,open(sys.argv[3],'w'),indent=1)
