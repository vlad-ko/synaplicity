"""python3 experiments.py results/results.json seed [count]"""
import collections,json,math,os,random,sys,time
from challenge import Challenger,here
from reality import Reality
from direct_history import replay
out={}; SEED=int(sys.argv[2]); COUNT=int(sys.argv[3]) if len(sys.argv)>3 else 4000
def put(k,v): out[k]=v; print(k,json.dumps(v),flush=True)
def near(R,x,y):
    """How much two things have in common: shared ancestors over all ancestors."""
    def up(n):
        if n not in R.rules: return {n}
        def names(e): return {e} if isinstance(e,str) else set().union(*[names(a) for a in e[1:]]) if isinstance(e,list) else set()
        return {n}.union(*[up(a) for a in names(R.rules[n])])
    a,b=up(x),up(y); return len(a&b)/len(a|b)
def auc(wrong,right): return round(sum((a<b)+.5*(a==b) for a in wrong for b in right)/(len(wrong)*len(right)),3) if wrong and right else None
def rate(x): return round(sum(x)/len(x),3) if x else None
def hidden(rules,looked,count,tag):
    """C1, C2, C4, C5, C7. A certain answer, in a world whose hidden cause may be at work."""
    first=collections.defaultdict(list); three=collections.defaultdict(list); size={True:[],False:[]}; c1=[0,0]; rank=collections.defaultdict(list); nothing=[0,0,0]; could=[]; made=collections.Counter(); alarms=collections.defaultdict(list)
    for k in range(count):
        r=random.Random(f'{SEED}-{k}'); R=Reality(f'{SEED}-{k}',roots=4 if rules<10 else 7,rules=rules); past=[R.happen(r.random()<.3,r)[1] for _ in range(40)]; v,odd=R.happen(r.random()<.6,r); seen=r.sample(list(R.rules),r.randint(*looked)); m=R.model(v,seen); ev=list(m['evidence']); C=Challenger(m); hidden_=[n for n in R.rules if n not in seen]; asks=R.roots+[n+'@0' for n in hidden_]; r.shuffle(asks)
        for ask in asks:
            a=C.established(ask,ev)
            if a=='contradiction': made['already contradicts itself']+=1; break
            if a!='open': break
        else: made['nothing certain']+=1; continue
        if a=='contradiction': continue
        truth=v[ask.split('@')[0]]; right=(a=='must')==truth; made['right' if right else 'wrong']+=1; look=[(n,0) for n in hidden_ if n+'@0'!=ask]; seenlook=lambda c:v[c['look'][:-2]]!=c['expect']
        _,S,done=C.touch_sets(ask,ev,200,8); size[right].append(len(S[0]) if S else 9)
        if not right: c1[0]+=1; c1[1]+=any(set(T)<=odd for T in S)
        cs=C.checks(ask,ev,S,look); exposing=[c for c in cs if seenlook(c)]
        if not right: could.append(bool(exposing))
        if S and not any(set(c['says'])&{'flips','may'} for c in cs): nothing[0]+=1; nothing[1]+=bool(exposing) and not right
        elif S: nothing[2]+=1
        w_size=lambda T:.5**len(T); w_past=lambda T:(sum(set(T)<=o for o in past)+.1)/(len(past)+1)*.5**len(T)
        def go(pick,store):
            E=list(ev); pool=list(look)
            for step in range(3):
                T=C.touch_sets(ask,E,200,8)[1] if step else S; c=C.checks(ask,E,T,pool) if step else cs; x=pick(T,c)
                if x is None: break
                n=x['look'][:-2]; hit=v[n]!=x['expect']
                if step==0: store[0].append(hit)
                if hit: store[1].append(1); return
                i='then '+n; 
                if i not in C.seen: C.add(i,n+'@0' if v[n] else ['not',n+'@0'])
                E.append(i); pool=[p for p in pool if p[0]!=n]
            else: store[1].append(0); return
            if step==0: store[0].append(0)
            store[1].append(0)
        def best(weight): return lambda T,c:max((x for x in c if score(T,x,weight)>0),key=lambda x:score(T,x,weight),default=None)
        def score(T,x,weight): return sum(weight(t)*{'flips':1,'may':.5,'same':0}[y] for t,y in zip(T,x['says']))
        for name,pick in {'challenge':best(w_size),'challenge with experience':best(w_past),'random, among things the model is sure of':lambda T,c:r.choice(c) if c else None,'nearest to the question':lambda T,c:max(c,key=lambda x:near(R,ask.split('@')[0],x['look'][:-2]),default=None)}.items():
            a1,a3=[],[]; go(pick,(a1,a3)); (alarms if right else first)[name]+=a1; 
            if not right: three[name]+=a3
        if not right and len(S)>1:
            good=[i for i,T in enumerate(S) if set(T)<=odd]
            if good:
                for name,w in(('size',w_size),('experience',w_past)):
                    o=sorted(range(len(S)),key=lambda i:-w(S[i])); rank[name].append(min(o.index(i) for i in good)+1)
    put(tag+'cases',dict(made)); put(tag+'C1 some touch set contains only rules that really slipped',dict(wrong_certainties=c1[0],covered=c1[1]))
    put(tag+'C2 first check exposes a wrong certainty',{**{k:rate(x) for k,x in first.items()},'any check could have':rate(could),'times as often as random':round(rate(first['challenge'])/rate(first['random, among things the model is sure of']),2)}); put(tag+'within three checks',{k:rate(x) for k,x in three.items()}); put(tag+'first check contradicts the model although the answer was right',{k:rate(x) for k,x in alarms.items()})
    put(tag+'C4 smallest touch set as a warning sign',dict(score=auc(size[False],size[True]),average_when_wrong=round(sum(size[False])/len(size[False]),2),average_when_right=round(sum(size[True])/len(size[True]),2)))
    put(tag+'C5 true explanation first in the list',{k:dict(first=rate([x==1 for x in v]),average_place=round(sum(v)/len(v),2)) for k,v in rank.items()}); put(tag+'C7 nothing to look at',dict(said_so=nothing[0],but_a_check_would_have_exposed_it=nothing[1],suggested_one=nothing[2]))
def four():
    """C3. One real mechanism removed from each #60 model. Only data differs."""
    D=json.load(open(here+'/domains.json')); rows={}
    for name,d in D.items():
        full=json.load(open(f"{here}/../common/domains/{d['from']}.json")); m=dict(steps=full['steps'],unknowns={k:v for k,v in full['unknowns'].items() if k not in d['drop']},start=full['start'],rules={**full['rules'],**d['set']},evidence=d['evidence']); real=replay(full,d['truth']); ev=list(d['evidence']); C=Challenger(m,d['definitions']); t=time.perf_counter(); got=C.challenge(d['ask'],ev,[tuple(x) for x in d['look']]); ms=1000*(time.perf_counter()-t); q=d['ask'].split('@'); truth=real[int(q[1]) if len(q)>1 else 0][q[0]]; c=got['next_check']; seen=None
        if c: n,t=c['look'].split('@'); seen=real[int(t)][n]
        place=next((i+1 for i,h in enumerate(got['hypotheses']) if set(h['touches'])<=set(d['unlocked'])),None); rows[name]=dict(removed=d['removed'],ask=d['ask'],established=got['established'],truth=truth,hypotheses=[h['touches'] for h in got['hypotheses']],place_of_the_removed_mechanism=place,next_check=c and c['look'],model_expects=c and c['expect'],reality_shows=seen,exposed=c is not None and seen!=c['expect'],ms=round(ms,1))
    put('C3 four domains',rows)
def unseen():
    """C6. Good and Turing: the share of surprises seen exactly once estimates how often the next one is of a new kind."""
    r=random.Random(SEED); rows={}
    for name,tail in(('a few common causes',1.5),('a long tail of rare causes',.8)):
        for n in(20,50,200):
            err=[];zero=[]
            for _ in range(400):
                K=r.choice([30,100,300]); p=[1/(i+1)**tail for i in range(K)]; z=sum(p); p=[x/z for x in p]; c=collections.Counter(r.choices(range(K),p,k=n)); est=sum(x==1 for x in c.values())/n; true=sum(x for i,x in enumerate(p) if i not in c); err.append(abs(est-true)); zero.append(true)
            rows[f'{name}, {n} surprises']=dict(average_error=round(sum(err)/400,3),if_we_assumed_none_left=round(sum(zero)/400,3))
    err=[]
    for _ in range(400): # a new kind of cause starts after we stopped counting
        c=collections.Counter(r.choices(range(10),k=200)); err.append(abs(sum(x==1 for x in c.values())/200-.3))
    rows['the world changes: 30% of the next surprises come from a cause that did not exist']=dict(average_error=round(sum(err)/400,3)); put('C6 how much is still unseen',rows)
def conspirators():
    """The predicted limits."""
    from kernel import Listed
    m=dict(steps=0,unknowns={'threat':'bool','f1':'bool','f2':'bool','f3':'bool'},rules={f'screen{i}':['or','threat',f'f{i}'] for i in(1,2,3)},evidence={'lit':dict(says=['and','screen1@0','screen2@0','screen3@0']),'one at most':dict(says=['<=',['count','f1','f2','f3'],1])}); C=Challenger(m,assumptions=['one at most']); a=C.challenge('threat',list(m['evidence']),[]); m2={**m,'rules':{**m['rules'],'harbour camera':'threat'}}; b=Challenger(m2,assumptions=['one at most']).challenge('threat',list(m['evidence']),[('harbour camera',0)])
    put('three screens',dict(hypotheses=[h['touches'] for h in a['hypotheses']],nothing_to_look_at=a['nothing_to_look_at'],with_an_independent_camera=b['next_check']))
def size():
    """How large can the model be?"""
    from world import company,incident
    rows={}
    for n in(100,1000,10_000):
        m=company(n); T,v,root=incident(m,1,200 if n>100 else 40); ev=list(m['evidence']); t=time.perf_counter(); C=Challenger(m); load=time.perf_counter()-t; r=random.Random(1); ms=[]; k=[]; done=0
        for x in [root]+r.sample(range(n),40):
            t=time.perf_counter(); a,S,d=C.touch_sets(f'broken{x}',ev,20,3); 
            if a in('must','ruled out'): ms.append(1000*(time.perf_counter()-t)); k.append(len(S)); done+=d
        ms.sort(); rows[n]=dict(beliefs=len(C.beliefs),load_s=round(load,2),certain_answers=len(ms),median_ms=round(ms[len(ms)//2],1),slowest_ms=round(ms[-1]),sets_found=sum(k),complete_lists=done)
    put('size of the model',rows)
if __name__=='__main__': four(); conspirators(); unseen(); size(); hidden(8,(3,4),COUNT,'8 rules: '); hidden(24,(6,8),2*COUNT,'24 rules: '); json.dump(out,open(sys.argv[1],'w'),indent=1)
