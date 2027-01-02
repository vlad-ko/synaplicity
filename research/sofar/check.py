"""H1 to H6 and D1 to D3. python3 check.py 500 [first seed]"""
import collections,itertools,json,random,sys,os
from sofar import *
import importlib.util
here=os.path.dirname(os.path.abspath(__file__)); sp=importlib.util.spec_from_file_location('rc',here+'/../relations/check.py'); rc=importlib.util.module_from_spec(sp); sys.path[1:1]=[here+'/../planner']; sp.loader.exec_module(rc)
# ---- between services ----
def company(r,numbers):
    k=r.randint(3,6); speaks={f'S{i}':([f'{i}a',f'{i}b'],[f'n{i}'] if numbers else []) for i in range(k)}; every=[x for a,_ in speaks.values() for x in a]; offers={}
    for w,(st,qu) in speaks.items():
        O=[]; others=[x for x in every if x not in st]
        for x in st:
            for _ in range(r.randint(1,2)):
                need=r.sample(others,r.choice([0,0,1,1,2])); un=r.sample(others,r.choice([0,1,1])) 
                if numbers and r.random()<.4: o=r.choice([q for _,z in speaks.values() for q in z if q!=qu[0]]); need=need[:1]+[f'{qu[0]} {r.choice(["<=",">="])} {o} + {r.randint(0,2)}']
                O.append(([x],need,un))
        if numbers: O+=[([f'{qu[0]} = {v}'],[],[]) for v in r.sample(range(4),1)]+[([f'{qu[0]} <= {r.randint(2,5)}'],[],[])]
        offers[w]=O
    return speaks,offers
def exact(rules,q): R=Rules(); [R.add(*x,f'r{k}') for k,x in enumerate(rules)]; return Views(R).answer(q)['answer']
def once(rules,q): R=Rules(); [R.add(*x,None) for x in rules]; return Question(R).ask(q)
def services(count,start):
    T=collections.Counter(); share=[]
    for seed in range(start,start+count):
        r=random.Random(seed); numbers=r.random()<.5; speaks,offers=company(r,numbers); on={(w,i):r.random()<.6 for w in offers for i in range(len(offers[w]))}; sent=[]; truth=[]; seq=collections.Counter(); told={}
        for day in range(5):
            if day:
                for k in on:
                    if r.random()<.18: on[k]=not on[k]
            for w in speaks:
                for i in range(len(offers[w])):
                    if told.get((w,i),False)!=on[w,i]: told[w,i]=on[w,i]; seq[w]+=1; sent.append((w,seq[w],day,i,offers[w][i],on[w,i]))
                seq[w]+=1; sent.append((w,seq[w],day,None,None,None))
            truth.append([offers[w][i] for (w,i),v in on.items() if v])
        late={w:r.choice([0,0,0,1,3,9]) for w in speaks}; arrive=[(e[2]+r.random()+late[e[0]]*r.random(),e) for e in sent]; 
        for e in list(arrive):
            if r.random()<.2: arrive.append((e[0]+r.random()*3,e[1])) # repeats
        for _ in range(3):
            now=r.uniform(.5,6); day=r.randint(0,min(4,int(now))); N=Reader(speaks); [N.hear(e) for t,e in sorted(arrive,key=lambda x:x[0]) if t<=now]; q=r.choice([x for a,_ in speaks.values() for x in a]+([f'n0 <= n1',f'n1 >= 2'] if numbers else [])); a=N.answer(q,day); w=exact(truth[day],q); late_=set(speaks)-N.complete(day); un=any(x[2] for x in truth[day])
            T['questions']+=1; T['everyone confirmed']+=not late_; T['settled']+=a['standing']=='settled'; T['settled but wrong']+=a['standing']=='settled' and a['answer']!=w
            if a['standing']=='settled' and a['answer']!=w and T['settled but wrong']<4: print(seed,q,a,w)
            if late_:
                T['someone is late']+=1; T['settled anyway']+=a['standing']=='settled'; T['so far']+=a['standing']=='so far'; T['so far, later reversed']+=a['standing']=='so far' and a['answer']!=w; T['concluding at once: wrong']+=a['answer']!=w
                firm=a['answer'] in('must','ruled out'); T['firm at once']+=firm; T['firm at once, wrong']+=firm and a['answer']!=w; T['no answer at once, wrong']+=not firm and a['answer']!=w
            if a['standing']=='so far':
                share.append(len(a['waiting_for'])/len(late_)); M=Reader(speaks); [M.hear(e) for e in N.heard.values()]; T['waits checked']+=1
                V,own=N.gather(day); L=late_-set(a['waiting_for']); T['not settled after the named ones confirm']+=bool(L) and V.answer(q)['grade'] in('stands','no dispute') and a['answer']!='undecided' and N.sure(V,own,q,L)!=a['answer']
            if late_ and not numbers and sum(len(speaks[z][0]) for z in late_)<=6: # every possible word from those we haven't fully heard
                S=[x for z in late_ for x in speaks[z][0]]; base=[x for z,x in N.standing(day) if z not in late_]; V={once(base+[([x],[],[]) for x,v in zip(S,c) if v],q) for c in itertools.product((0,1),repeat=len(S))}; sure=len(V)==1 and V!={'undecided'}; T['could be settled']+=sure; T['could be settled, and was']+=sure and a['standing']=='settled'; T['settled beyond what is possible']+=a['standing']=='settled' and len(V)>1
    share.sort(); return dict(T),dict(named_share_median=round(share[len(share)//2],2),mean=round(sum(share)/len(share),2))
# ---- disputes ----
def disputes(count,start):
    T=collections.Counter()
    for seed in range(start,start+count):
        r=random.Random(seed); rules=[(H,N,U,w if r.random()<.75 else None) for H,N,U,w in rc.case(r,r.random()<.5)][:7]; W=[x[3] for x in rules if x[3]]; hard=[x for x in rules if not x[2]]; ok=lambda on:rc.worlds([x for x in hard if x[3] is None or x[3] in on]).any()
        if not ok(set()): T['undisputed part contradictory']+=1; T['wrong']+=not Views(rules).broken; continue
        good=[set(c) for k in range(len(W)+1) for c in itertools.combinations(W,k) if ok(set(c))]; views=[g for g in good if not any(g<h for h in good)]; X=Views(rules); un=any(x[2] for x in rules)
        for q in(r.choice(rc.P),rc.rel(r)):
            A=[rc.brute(rules,v,q) for v in views]; a=X.answer(q); common=rc.brute(rules,set.intersection(*views),q); T['questions']+=1; firm=('must','ruled out'); all_=set(A); g=a['grade']
            old=X.Q.ask(q,W)
            if len(views)>1 or len(views[0])<len(W): T['disputed']+=1; T['#82 said contradiction']+=old=='contradiction'; T['#82 said contradiction, something stands']+=old=='contradiction' and g in('stands','stands either way') and a['answer'] in firm; T['grade: '+g]+=1
            if g=='stands': T['wrong']+=all_!={a['answer']}
            elif g=='stands either way': T['wrong']+=all_!={a['answer']}; T['stands missed']+=not un and common in firm
            elif g=='depends who is right': T['wrong']+=len(all_)<2 or set(a['if_wrong'])!=all_
            elif g=='no dispute': T['wrong']+=all_!={a['answer']}
            else: T['wrong']+=1
            if not un and common in firm and g!='stands' and g!='no dispute': T['stands missed']+=1
    return dict(T)
def codex81(path):
    """#81's six cases. Its reports are trusted, its mappings are not."""
    want=[(None,None),('no','listed-maps'),(None,None),('yes','reports'),('yes','listed-maps'),('no','reports')]; n=0
    for (title,rep,maps,q,_,_),w in zip(json.load(open(path)),want):
        lim=lambda t:[(t[0].replace('zero',ZERO),t[1].replace('zero',ZERO),t[3]),(t[1].replace('zero',ZERO),t[0].replace('zero',ZERO),-t[2])]; rules=[(lim(t),[],[],None) for t in rep]+[([x for t in m for x in lim(t)],[],[],k) for k,m in maps.items() if m]; ask=tuple(lim(q)); X=Views(rules); say=lambda a:{'must':'yes','ruled out':'no'}.get(a)
        alone=say(Question(Rules([x for x in rules if x[3] is None])).ask_parts(list(ask),None)); e=X.each(ask); bad_alone=[c for c in X.conflicts if len(c)==1]; got=(alone,'reports') if alone else (say(next(iter(e))),'listed-maps') if len(e)==1 and say(next(iter(e))) and not bad_alone else (None,None); ok=got==w and (alone is None or say(X.stands(ask))==alone); n+=ok; print(title,got,'mappings that fail on their own:',bad_alone,'' if ok else 'DIFFERENT')
    return n
if __name__=='__main__':
    k=int(sys.argv[1]); z=int(sys.argv[2]) if sys.argv[2:] and sys.argv[2].isdigit() else 0; a,b=services(k,z); print(json.dumps(a)); print(json.dumps(b)); c=disputes(k//2,z); print(json.dumps(c)); bad=a['settled but wrong']+a['not settled after the named ones confirm']+a['settled beyond what is possible']+c['wrong']+c['stands missed']
    if sys.argv[3:]: bad+=6-codex81(sys.argv[3])
    sys.exit(bool(bad))
