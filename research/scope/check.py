"""V1 to V4, E1, E2, N1, N2. python3 check.py 300 [first seed]"""
import collections,itertools,json,random,sys,os,importlib.util
from grants import *
here=os.path.dirname(os.path.abspath(__file__))
def old():
    sp=importlib.util.spec_from_file_location('sofar84',here+'/../sofar/sofar.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
S84=old()
def company(r,numbers):
    """Independent services, each with its own small job. Objections name two things. Tight grants say 'only together', loose ones just list the names."""
    k=r.randint(4,7); own={f'S{i}':[f'{i}a',f'{i}b'][:r.randint(1,2)] for i in range(k)}; every=[x for v in own.values() for x in v]; qn={w:f'n{w[1:]}' for w in own if numbers and r.random()<.6}; job={}; tight={}; loose={}
    for w,st in own.items():
        O=[]; T=[]; others=[x for x in every if x not in st]
        for x in st:
            reads=r.sample(others,min(len(others),r.randint(1,3))); given=r.sample(reads,r.choice([0,0,1])); free=[z for z in reads if z not in given]
            if qn and r.random()<.5: free=free+[r.choice(list(qn.values()))]
            T.append(shape('say',x,given,free))
            for _ in range(r.randint(1,2)): O.append(make(r,T[-1]))
        if w in qn:
            pair=('0',qn[w]) if r.random()<.7 or len(qn)<2 else (r.choice([q for q in qn.values() if q!=qn[w]]),qn[w]); T.append(shape('limit',pair,(),r.sample(others,1))); O+=[make(r,T[-1]) for _ in range(r.randint(1,2))]
        L=list(T)
        if r.random()<.5: two=r.sample(every,2); T.append(shape('forbid',None,two)); L.append(shape('forbid',None,(),two)); O.append((['clash'],two,[]))
        job[w]=O; tight[w]=T; loose[w]=L
    return own,qn,job,tight,loose
def make(r,sh):
    """A random record inside a shape."""
    act,about,given,reads=sh; N=list(given); U=[]
    for z in r.sample(sorted(reads),r.randint(0,len(reads))):
        t=z if not z.startswith('n') else f'{z} {r.choice(["<=",">="])} {r.randint(0,3)}'
        (N if r.random()<.5 else U).append(t)
    if act=='limit':
        a,b=sorted(about); H=[f'{b} {r.choice(["<=",">=","="])} {r.randint(0,3)}' if a=='0' else f'{a} {r.choice(["<=",">="])} {b} + {r.randint(0,2)}']
    elif act=='forbid': H=['clash']; N=N or sorted(reads)[:1]
    else: H=[about]
    return H,N,U
def run(r,own,job,grants,cheat=0):
    """Six days of work, delivered late, repeated and out of order."""
    ev=[]; n=collections.Counter(); told={}; on={(w,i):r.random()<.6 for w in job for i in range(len(job[w]))}; bad=[]
    def say(w,d,i,body,s=True): n[w]+=1; ev.append((w,n[w],d,i,body,s))
    k=0
    for w,T in grants.items():
        for sh in T: say('owner',0,f'g{k}',('grant',w,sh,False,0,99)); k+=1
    every=[x for v in own.values() for x in v]
    for d in range(1,5):
        for w in job:
            for i,x in enumerate(job[w]):
                if d>1 and r.random()<.15: on[w,i]=not on[w,i]
                if told.get((w,i),False)!=on[w,i]: told[w,i]=on[w,i]; say(w,d,i,('rule',x),on[w,i])
            if r.random()<cheat:
                x=r.choice([([r.choice([z for z in every if z not in own[w]])],[],[]),(['clash'],[r.choice(every)],[])])
                if not any(fits(sh,x) for sh in grants[w]): say(w,d,f'over{d}',('rule',x)); bad.append((w,f'over{d}'))
            say(w,d,None,None,True)
        say('owner',d,None,None,True)
    return ev,bad
def deliver(r,ev,services):
    late={w:r.choice([0,0,0,1,3,9]) for w in services}; out=[(e[2]+r.random()*(1+late.get(e[0],0)),e) for e in ev]; return out+[(t+2*r.random(),e) for t,e in out if r.random()<.15]
def desk(grants,ev,enforce=True): D=Desk(['owner'],grants,enforce); [D.hear(e) for e in ev]; return D
def sample(r,D,q,day,a,tries):
    """Look for a future, inside the grants, that changes the answer. True if one turns up."""
    _,_,_,held,late=D.table(day); st=[k for k,(d,b) in D.standing(day).items() if b[0]=='rule' and k[0] in late]; sh=[(w,x) for w in sorted(late) for x in D.future(w,day,day)]
    for _ in range(tries):
        X=Desk(D.roots,D.services,D.enforce); X.heard=dict(D.heard)
        for k in st:
            if r.random()<.4: X.heard[k[0],1000+len(X.heard)]=(k[0],1000+len(X.heard),day,k[1],('rule',([],[],[])),False)
        for w,x in sh:
            for _ in range(r.choice([0,1,1,2])): m=1000+len(X.heard); X.heard[w,m]=(w,m,day,f'new{m}',('rule',make(r,x)),True)
        if answer(Net(*X.table(day)[:2]),q)[0]!=a: return True
    return False
def main(count,start):
    T=collections.Counter(); W=collections.Counter()
    for seed in range(start,start+count):
        r=random.Random(seed); numbers=r.random()<.5; own,qn,job,tight,loose=company(r,numbers); rr=random.Random(seed+1); ev,_=run(rr,own,job,tight); when=deliver(r,ev,own); m=r.choice([3,4,5]); ev2=[e if e[4] is None or e[4][0]!='grant' else None for e in ev]
        for _ in range(2):
            now=r.uniform(1,6); day=r.randint(1,min(4,int(now))); seen=[e for t,e in sorted(when,key=lambda x:x[0]) if t<=now or e[0]=='owner' and e[2]<=day]; D=desk(tight,seen); q=r.choice([x for v in own.values() for x in v]+([f'{r.choice(list(qn.values()))} <= 1'] if qn else [])); a=D.ask(q,day); true=answer(Net(*desk(tight,ev).table(day)[:2]),q)[0]; late=D.services-D.complete(day); ok=a['standing']=='settled'
            T['questions']+=1; T['everyone confirmed']+=not late; T['settled']+=ok; T['settled but changed']+=ok and a['answer']!=true
            if ok and a['answer']!=true and T['settled but changed']<4: print('CHANGED',seed,q,day,a,true,late)
            K='with numbers' if qn else 'no numbers'
            if late:
                T['someone late']+=1; T['settled anyway']+=ok; T['concluding at once: wrong']+=a['answer']!=true; can=ok or not sample(r,D,q,day,a['answer'],150); T['could be settled']+=can; T[K+': could be']+=can; T[K+': settled']+=ok; T['so far, no change found']+=can and not ok
                T['unfinished check']+=not ok and D.sure(q,day)[0] is None
                g=iter([x for w in loose for x in loose[w]]); lo=[(e[:4]+(('grant',e[4][1],next(g),*e[4][3:]),e[5])) if e[4] and e[4][0]=='grant' else e for e in sorted({e[:2]:e for e in seen}.values(),key=lambda e:(e[0]!='owner',e[0],e[1]))]; L=desk(loose,lo); ls=L.ask(q,day)['standing']=='settled'; T['loose grants: settled']+=ls
                wide={w:[sh if sh[0]!='forbid' else shape('forbid',None,(),[x for v in own.values() for x in v]) for sh in tight[w]] for w in tight}; g=iter([x for w in wide for x in wide[w]]); B=desk(wide,[(e[:4]+(('grant',e[4][1],next(g),*e[4][3:]),e[5])) if e[4] and e[4][0]=='grant' else e for e in sorted({e[:2]:e for e in seen}.values(),key=lambda e:(e[0]!='owner',e[0],e[1]))]); T['broad objections: settled']+=B.ask(q,day)['standing']=='settled'
                if any(sh[0]=='forbid' for w in late for sh in tight.get(w,())): T['a late one may object']+=1; T['a late one may object: tight']+=ok; T['a late one may object: loose']+=ls
                R=S84.Reader({w:(own[w],[qn[w]] if w in qn else [],sorted({z for _,_,gi,re in tight[w] for z in gi|re}),any(s[0]=='forbid' for s in tight[w])) for w in own}); [R.hear((e[0],e[1],e[2],e[3],e[4][1] if e[4] else None,e[5])) for e in seen if e[0]!='owner']; T['#84: settled']+=R.answer(q,day)['standing']=='settled'
                if not ok: W[len(a['waiting_for'])]+=1
    return dict(T),dict(sorted(W.items()))
def cheats(count,start):
    T=collections.Counter()
    for seed in range(start,start+count):
        r=random.Random(seed); own,qn,job,tight,_=company(r,False); ev,bad=run(random.Random(seed+1),own,job,tight,cheat=.04); when=deliver(r,ev,own)
        for _ in range(2):
            now=r.uniform(1,6); day=r.randint(1,min(4,int(now))); seen=[e for t,e in when if t<=now or e[0]=='owner' and e[2]<=day]; q=r.choice([x for v in own.values() for x in v])
            for name,en in(('held back',True),('trusted',False)):
                D=desk(tight,seen,en); a=D.ask(q,day); F=desk(tight,ev,en); true=F.ask(q,day)
                if a['standing']=='settled' and D.services-D.complete(day): T[name+': settled early']+=1; T[name+': changed']+=a['answer']!=true['answer']
                if en: here_={f'{w}: {i}' for w,i in bad if any(e[0]==w and e[3]==i and e[2]<=day for e in ev)}; got=dict(true.get('held back',[])); T['oversteps']+=len(here_); T['oversteps missed']+=set(got)!=here_; T['would have mattered']+=sum(v!='no difference' for v in got.values())
    return dict(T)
def scope(count,start):
    """N1: no other set of shapes covers the job with less. N2: how often no single largest safe authority exists, and whether the smallest cut is right."""
    T=collections.Counter()
    for seed in range(start,start+count):
        r=random.Random(seed); own,qn,job,tight,loose=company(r,False); w=r.choice(list(job)); J=job[w]; E=least(J); T['jobs']+=1; T['does not cover']+=not all(any(fits(s,x) for s in E) for x in J); cov=lambda X:all(any(fits(s,x) for s in X) for x in J)
        for i,s in enumerate(E): # try every one-step narrower version of each part
            less=[(s[0],s[1],s[2]|{z},s[3]-{z}) for z in s[3]]+[(s[0],s[1],s[2],s[3]-{z}) for z in s[3]]; T['narrower tried']+=1+len(less); T['a narrower one covers']+=cov(E[:i]+E[i+1:])+sum(cov(E[:i]+[z]+E[i+1:]) for z in less)
        T['another minimal one']+=any(cov(tight[w]) and not all(any(within(e,t) for t in X) for e in E) for X in(tight[w],loose[w]) if cov(X))
        ev,_=run(random.Random(seed+1),own,job,loose); when=deliver(r,ev,own); day=2; seen=[e for t,e in when if t<=3 or e[0]=='owner' and e[2]<=day]; D=desk(loose,seen); q=r.choice([x for v in own.values() for x in v]); late=D.services-D.complete(day); A=[(v,sh) for v in sorted(late) for sh in D.future(v,day,day)]
        if not late or len(A)>6 or D.ask(q,day)['standing']=='settled': continue
        ok={c:bool(D.sure(q,day,skip=[A[i] for i in c])[0]) for k in range(len(A)+1) for c in itertools.combinations(range(len(A)),k)}; good=[set(c) for c in ok if ok[c]]; T['unsettled questions']+=1; C=D.cut(q,day); T['cut wrong']+=(len(C) if C is not None else None)!=(min(map(len,good)) if good else None)
        T['less authority settled less']+=any(ok[c] and not ok[d] for c in ok for d in ok if set(c)<set(d)); least_=[g for g in good if not any(h<g for h in good)]; T['can be settled by narrowing']+=bool(good); T['several different largest safe authorities']+=len(least_)>1
    return dict(T)
if __name__=='__main__':
    k=int(sys.argv[1]); z=int(sys.argv[2]) if sys.argv[2:] else 0; a,w=main(k,z); print(json.dumps(a)); print('waiting for',json.dumps(w)); b=cheats(k,z); print(json.dumps(b)); c=scope(k,z); print(json.dumps(c)); sys.exit(bool(a['settled but changed']+b['held back: changed']+b['oversteps missed']+c['does not cover']+c['a narrower one covers']+c['cut wrong']+c['another minimal one']))
