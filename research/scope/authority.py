"""A1 to A3. Authority given, passed on, ended, disputed and looked up in the past, against a separate calculation. python3 authority.py 1000 [first seed]"""
import collections,itertools,json,random,sys
from grants import *
def separate(G,A,roots,day):
    """Walk every chain of distinct grants from a root, by hand."""
    def above(k): # everyone who could stand above this grant on some chain
        seen={k}; todo=[k]; who={k[0]}
        while todo:
            x=todo.pop()
            if x[0] in roots: continue
            for p,(h,sh,more,a,b) in G.items():
                if p not in seen and p!=x and h==x[0] and more and within(G[x][1],sh): seen.add(p); todo.append(p); who.add(p[0])
        return who
    dead={k for k in G if not G[k][3]<=day<=G[k][4] or any(g==k and f<=day and w in above(k) for (w,f,g) in A)}; good=set()
    def walk(k,path):
        if k in dead: return False
        if k[0] in roots: return True
        return any(walk(p,path|{p}) for p,(h,sh,more,a,b) in G.items() if p not in path and h==k[0] and more and within(G[k][1],sh))
    return {k for k in G if walk(k,{k})}
def world(r):
    P=[f'P{i}' for i in range(r.randint(2,6))]; S=[shape('say','x',(),('y','z')),shape('say','x',(),('y',)),shape('say','x',('y',),()),shape('say','x')]; ev=[]; n=collections.Counter(); ids=[]
    def say(w,d,i,body,s=True): n[w]+=1; ev.append((w,n[w],d,i,body,s))
    for d in range(1,7):
        for w in ['root',*P]:
            if r.random()<(.55 if w=='root' else .4): i=f'g{n[w]}'; a=r.choice([1,d,d]); say(w,d,i,('grant',r.choice(P),r.choice(S),r.random()<.7,a,r.choice([99,99,d+1,d+3]))); ids.append((w,i))
            if ids and r.random()<.2: say(w,d,f'e{n[w]}',('end',r.choice(ids),r.choice([0,d,d])))
            if ids and r.random()<.05:
                k=r.choice(ids)
                if k[0]==w: b=next(e[4] for e in ev if (e[0],e[3])==k); say(w,d,k[1],b,False) # the grant record itself withdrawn
            if r.random()<.25: say(w,d,f'x{n[w]}',('rule',(['x'],r.choice([[],['y']]),r.choice([[],['z']]))))
            say(w,d,None,None,True)
    return P,ev
def run(count,start):
    T=collections.Counter()
    for seed in range(start,start+count):
        r=random.Random(seed); P,ev=world(r); D=Desk(['root'],P); [D.hear(e) for e in ev]
        for _ in range(4):
            known=r.randint(1,6); day=r.randint(1,known); G,A,O=D.book(known); mine=D.valid(day,known); want=separate(G,[(w,f,g) for (w,_),(g,f) in A.items()],D.roots,day); T['lookups']+=1; T['about the past, knowing more']+=day<known; T['wrong']+=mine!=want; T['grants that held']+=len(mine); T['grants that did not']+=len(G)-len(mine)
            # through the ordinary engine: does the record count, exactly when its sender had authority on the day it was sent?
            R,W,L,held,_=D.table(day,known); N=Net(R,W)
            for k,(d,rule) in O.items():
                if d>day or k[0]=='root': continue
                live=any(G[g][0]==k[0] and fits(G[g][1],rule) for g in separate(G,[(w,f,g) for (w,_),(g,f) in A.items()],D.roots,d)); a=answer(N,f'may say {k[0]}/{k[1]}')[0]; T['records checked']+=1; T['records wrong']+=(a=='must')!=live or (k in held)==live
        # a circle: two services that only authorize each other
        C=Desk(['root'],['A','B']); sh=shape('say','x')
        for n,e in enumerate([('A','gA',('grant','B',sh,True,0,99)),('B','gB',('grant','A',sh,True,0,99)),('A','r',('rule',(['x'],[],[])))]): C.hear((e[0],n+1 if e[0]!='B' else 1,1,e[1],e[2],True))
        T['circles that held']+=bool(C.valid(1)) or C.now('x',1)[0]=='must'
    return dict(T)
def endings(count,start):
    """A3. End an authority from today, or declare it never valid. What happens to answers about earlier days?"""
    T=collections.Counter()
    for seed in range(start,start+count):
        r=random.Random(seed); P,ev=world(r); D=Desk(['root'],P); [D.hear(e) for e in ev]; G=[k for k in D.book(6)[0] if k[0]=='root']
        if not G: continue
        g=r.choice(G); before={d:[D.now('x',6)[0] if False else answer(Net(*D.table(d,6)[:2]),'x')[0]] for d in range(1,7)}
        for how,f in(('from today',7),('never valid',0)):
            X=Desk(D.roots,P); X.heard=dict(D.heard); X.hear(('root',900,7,'end',('end',g,f),True)); now={d:[answer(Net(*X.table(d,7)[:2]),'x')[0]] for d in range(1,7)}; T[how+': asked']+=6; T[how+': past answers moved']+=sum(before[d]!=now[d] for d in before); T[how+': what we believed then, moved']+=sum(answer(Net(*X.table(d,d)[:2]),'x')[0]!=answer(Net(*D.table(d,d)[:2]),'x')[0] for d in range(1,7))
    return dict(T)
def disputed():
    """Someone with authority to object says a grant should not hold."""
    sh=shape('say','x'); D=Desk(['root','auditor'],['A','B']); E=[('root',1,1,'gA',('grant','A',sh,True,1,99),True),('A',1,1,'gB',('grant','B',sh,False,1,99),True),('B',1,1,'r',('rule',(['x'],[],[])),True),('B',2,1,'o',('rule',(['z'],[],[])),True)]; [D.hear(e) for e in E]; a=D.now('x',1)[0]; D.hear(('auditor',1,1,'no',('rule',(['clash'],['grant root/gA'],[])),True)); b,why=D.now('x',1); D.hear(('auditor',2,2,'no',('rule',(['clash'],['grant root/gA'],[])),False)); return dict(before=a,disputed=b,dispute=why,after_the_objection_is_withdrawn=D.now('x',2)[0],about_day_1_still=D.now('x',1)[0])
if __name__=='__main__':
    k=int(sys.argv[1]); z=int(sys.argv[2]) if sys.argv[2:] else 0; a=run(k,z); print(json.dumps(a)); b=endings(k,z); print(json.dumps(b)); c=disputed(); print(json.dumps(c)); sys.exit(bool(a['wrong']+a['records wrong']+a['circles that held']+b['from today: past answers moved']) or c['disputed']!='depends')
