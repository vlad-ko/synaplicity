"""F2, F5, F6, F7 and the predicted counterexamples. python3 experiments.py results/experiments.json"""
import itertools,json,math,random,sys,time
from fractions import Fraction
from pieces import Situation,TooBig
from scalars import *
from choose import plan_exists,every_plan
from kernel import Listed,Missing,facts
from symbolic import Symbolic
import vary
out={}
def put(k,v): out[k]=v; print(k,json.dumps(v,default=str),flush=True)
def must(x,*a):
    if not x: raise AssertionError(a)

def scalars(count): # F2
    n=dict(count=0,chance=0,fewest=0,blame=0,reasons=0); wrong=0
    for seed in range(count):
        m,qs=vary.model(seed); r=random.Random(seed); L=Listed(m); E=Situation(m); names=m['unknowns']; vals=lambda x:[False,True] if x=='bool' else list(range(x[0],x[1]+1)); ch={}; pay={}
        for u,x in names.items(): w=[r.randint(1,9) for _ in vals(x)]; ch[u]={v:Fraction(a,sum(w)) for v,a in zip(vals(x),w)}; pay[u]={v:r.randint(0,4) for v in vals(x)}
        for q in qs:
            try: ws=list(L.worlds(q.get('change'))); told=facts(L.model,q); f=[[bool(x) for x in L.truth(e,[(u,a,a) for u,a,b in ws])] for _,e in told]; g=[bool(x) for x in L.truth(q['ask'],ws)]
            except Missing: continue
            fine=[all(c) for c in zip(*f)] if f else [True]*len(ws); price={i:r.randint(1,5) for i,_ in told}
            for name,K,wt,soft,each,plus in(('count',Count,None,None,lambda i,u:1,sum),('chance',Chance,ch,None,lambda i,u:math.prod(ch[k][u[k]] for k in names),sum),('fewest',Fewest,pay,price,lambda i,u:sum(pay[k][u[k]] for k in names)+sum(price[told[j][0]] for j in range(len(told)) if not f[j][i]),lambda x:min(x,default=float('inf'))),
                                        ('blame',Blame,None,{i:frozenset([frozenset([i])]) for i,_ in told},lambda i,u:frozenset(told[j][0] for j in range(len(told)) if not f[j][i]),lambda x:smallest(set(x)))):
                got=E.weigh(q,K,wt,soft); n[name]+=1
                for x in(True,False):
                    want=plus([each(i,w[0]) for i,w in enumerate(ws) if g[i]==x and (soft or fine[i])]); wrong+=got[x]!=want
                if name=='blame': # the smallest sets of evidence that force the answer are the smallest sets that meet every one of these
                    for x in(True,False):
                        ids=[i for i,_ in told]; hit=smallest({frozenset(c) for k in range(len(ids)+1) for c in itertools.combinations(ids,k) if all(set(c)&b for b in got[x])}); real=smallest({frozenset(c) for k in range(len(ids)+1) for c in itertools.combinations(ids,k) if not any(g[i]==x and all(f[ids.index(y)][i] for y in c) for i in range(len(ws)))}); n['reasons']+=1; wrong+=hit!=real
    put('F2 one routine, five kinds of number',dict(compared=n,wrong=wrong))

def choosing(count): # F5
    bad=0; yes=0
    for seed in range(count):
        r=random.Random(seed); u={k:'bool' for k in('h1','h2','n1','a1','a2')}; f=lambda d,ns:r.choice(ns) if d==0 or r.random()<.2 else [r.choice(['and','or','=']),f(d-1,ns),f(d-1,ns)] if r.random()<.8 else ['not',f(d-1,ns)]
        m=dict(steps=0,unknowns=u,rules={'s1':f(1,['h1','h2','n1']),'s2':f(2,['h1','h2','n1','a1']),'works':['or',f(3,['h1','h2','a1','a2','n1']),f(1,['s1','s2','a2'])]},evidence={'e':dict(says=f(1,['h1','h2','n1']))})
        ev=['e'] if r.random()<.5 else []; st=[(['s1'],'a1'),(['s2'],'a2')]; a,_=plan_exists(m,'works@0',ev,st); b=every_plan(m,'works@0',ev,st); bad+=a!=b; yes+=b
    speed={}
    for n in(4,8,12,16): # a partner sends n signals. Each is copied with a slip that a second signal reveals. The plan must answer whether most are on
        sig=[f's{i}' for i in range(n)]; m=dict(steps=0,unknowns={**{x:'bool' for x in sig},'a':'bool'},rules={'works':['=','a',['<=',n//2,['count',*sig]]]},evidence={}); t=time.perf_counter()
        try: ok,s=plan_exists(m,'works@0',[],[(sig,'a')]); speed[n]=dict(plan=ok,seconds=round(time.perf_counter()-t,3),widest=s.widest)
        except TooBig as x: speed[n]=dict(stopped=str(x),seconds=round(time.perf_counter()-t,3))
    put('F5 choose',dict(random_games=count,a_plan_exists=yes,wrong=bad,plans_for_12_signals='2^4096',speed=speed))
    # two people who cannot talk: a sees s, b sees t. Every winning condition on (s,t,a,b) is a set of 16 cells
    cells=list(itertools.product((0,1),repeat=4)); plans=[(x,y) for x in itertools.product((0,1),repeat=2) for y in itertools.product((0,1),repeat=2)]; P=[sum(1<<cells.index((s,t,x[s],y[t])) for s in(0,1) for t in(0,1)) for x,y in plans]; fooled=0; real=0; least=None
    def seq(w,first): # the second person is wrongly assumed to know everything
        if first=='a': return all(any(all(any(w>>cells.index((s,t,a,b))&1 for b in(0,1)) for t in(0,1)) for a in(0,1)) for s in(0,1))
        return all(any(all(any(w>>cells.index((s,t,a,b))&1 for a in(0,1)) for s in(0,1)) for b in(0,1)) for t in(0,1))
    for w in range(1<<16):
        team=any(w&p==p for p in P); real+=team
        if not team and seq(w,'a') and seq(w,'b'):
            fooled+=1; lose=[c for i,c in enumerate(cells) if not w>>i&1]
            if least is None or len(lose)<len(least): least=lose
        must(not(team and not(seq(w,'a') and seq(w,'b'))),w)
    known=sum(1<<i for i,(s,t,a,b) in enumerate(cells) if (a^b)==(s&t)); must(seq(known,'a') and seq(known,'b') and not any(known&p==p for p in P))
    put('two people who cannot talk',dict(all_games=1<<16,the_team_can_win=real,both_orders_wrongly_say_yes=fooled,fewest_losing_cells_s_t_a_b=least,the_famous_game_is_one_of_them=True))

def fragile(count): # F6
    def run(seed,past):
        r=random.Random(seed); n=r.randint(3,6); looks=[r.random()<.85 for _ in range(n)]; share=[r.random()<.6 for _ in range(n)]
        def episode():
            T=r.random()<.5; C=r.random()<.3; return T,[((T and l) or r.random()<.08 or (C and h)) and not r.random()<.08 for l,h in zip(looks,share)]
        T,seen=episode(); U={'target':'bool'}; R={}; W={}
        for i in range(n):
            U[f'false{i}']=U[f'miss{i}']='bool'; W[f'false{i}']=W[f'miss{i}']={False:0,True:1}; R[f'lit{i}']=['and',['or',['and','target',looks[i]],f'false{i}'],['not',f'miss{i}']]
        m=dict(steps=0,unknowns=U,rules=R,evidence={f'e{i}':dict(says=f'lit{i}@0' if x else ['not',f'lit{i}@0']) for i,x in enumerate(seen)}); w=Situation(m).weigh(dict(ask='target',evidence=list(m['evidence'])),Fewest,W)
        # after the recorded test: errors in past episodes whose truth became known. Sensors that fail together count once
        err=[]
        for _ in range(past): t,o=episode(); err.append([x and not(t and l) for x,l in zip(o,looks)])
        group=list(range(n))
        for i in range(n):
            for j in range(i):
                a=sum(e[i] for e in err); b=sum(e[j] for e in err); ab=sum(e[i] and e[j] for e in err)
                if ab>=3 and ab*past>2*a*b: group=[group[j] if g==group[i] else g for g in group]
        lit=[i for i in range(n) if seen[i]]; return T,w,len({group[i] for i in lit}),n
    rows=[]
    for s in range(count):
        T,w,g,n=run(s,40)
        if min(w.values())==0 and w[True]!=w[False]: says=w[True]==0; rows.append((says==T,max(w.values()),min(max(w.values()),g) if says else max(w.values()),says))
    def auc(k,rows):
        R=[x[k] for x in rows if x[0]]; W=[x[k] for x in rows if not x[0]]; return round(sum((a<b)+.5*(a==b) for a in W for b in R)/(len(W)*len(R)),3)
    yes=[x for x in rows if x[3]]
    put('F6 fragility',dict(certain_answers=len(rows),wrong=sum(not x[0] for x in rows),chance_a_wrong_one_looks_more_fragile=auc(1,rows),only_answers_that_say_the_target_is_real=dict(n=len(yes),wrong=sum(not x[0] for x in yes),recorded=auc(1,yes),after_learning_who_fails_together=auc(2,yes)),added_later_all=auc(2,rows)))

def motion(): # F7. Boxes instead of tables. Combine is one step with its error bound, Forget keeps the widest case
    def swing(v0,v1,k,sign=-1,T=2,line=1020,grow=1.0):
        """x''=sign*x from 0. Every step adds the most that the left-out terms can be."""
        dt=1/k; a,b=1+sign*dt*dt/2,dt; c,d=sign*dt,1+sign*dt*dt/2; lo=hi=None; M=[[1,0],[0,1]]; ex=ev=0.0; top_lo=0.0; top_hi=0.0; big=max(abs(v0),abs(v1))*grow; rest=big*dt**3/6
        for _ in range(int(T*k)):
            M=[[a*M[0][0]+b*M[1][0],a*M[0][1]+b*M[1][1]],[c*M[0][0]+d*M[1][0],c*M[0][1]+d*M[1][1]]]; ex,ev=abs(a)*ex+abs(b)*ev+rest,abs(c)*ex+abs(d)*ev+rest
            p=sorted((M[0][1]*v0,M[0][1]*v1)); top_lo=max(top_lo,p[0]-ex); top_hi=max(top_hi,p[1]+ex+big*dt*dt/8)
        return 'must' if top_lo>line else 'ruled out' if top_hi<line else 'open'
    r={f'{a} to {b}':{k:swing(a,b,k) for k in(2,4,8,16,32,64,256)} for a,b in((1008,1012),(1024,1030),(1015,1025),(1020,1020))}; truth={'1008 to 1012':'ruled out','1024 to 1030':'must','1015 to 1025':'open','1020 to 1020':'ruled out'}
    wrong=sum(x not in('open',truth[k]) for k,v in r.items() for x in v.values())
    fall={T:{k:swing(1000,1000,k,1,T,line=1000*math.sinh(T)*.99,grow=math.cosh(T)) for k in(4,16,64,256,1024)} for T in(2,6,10)} # falling away from balance: errors grow
    put('F7 motion with a bound on its own error',dict(swing=r,wrong=wrong,falling_from_balance_where_the_truth_is_must=fall))

def breaks(): # where tangle wins
    watch={}
    for n in(4,8,12,16,20): # one person sees n readings of the same hidden thing. Each may be off
        m=dict(steps=0,unknowns={'h':'bool',**{f'off{i}':'bool' for i in range(n)}},rules={f's{i}':['if',f'off{i}',['not','h'],'h'] for i in range(n)},sees={'watcher':[f's{i}' for i in range(n)]},evidence={'same':dict(says=['and',*[f's{i}@0' for i in range(n)]])}); q=dict(ask=['knows','watcher',0,['or','h',['<=',n-1,['count',*[f'off{i}' for i in range(n)]]]]],evidence=['same']); row={}
        for name,e in(('pieces',Situation(m)),('solver',Symbolic(m,60000))): t=time.perf_counter(); a=e.answer(q)['answer']; row[name]=[a,round(time.perf_counter()-t,3)]
        row['widest']=0; watch[n]=row
    put('the watcher',watch); dense={}
    for n in(10,20,40,80):
        r=random.Random(n); cl=[['or',*[x if r.random()<.5 else ['not',x] for x in r.sample([f'x{i}' for i in range(n)],3)]] for _ in range(int(3.5*n))]; m=dict(steps=0,unknowns={f'x{i}':'bool' for i in range(n)},rules={},evidence={f'e{i}':dict(says=c) for i,c in enumerate(cl)}); q=dict(ask='x0',evidence=list(m['evidence'])); row={}
        for name,e in(('pieces',Situation(m)),('solver',Symbolic(m,60000))): t=time.perf_counter(); a=e.answer(q)['answer']; row[name]=[a,round(time.perf_counter()-t,3)]
        dense[n]=row
    put('everything touches everything',dense)
if __name__=='__main__':
    quick='quick' in sys.argv; scalars(60 if quick else 250); choosing(150 if quick else 500); fragile(300 if quick else 3000); motion()
    if not quick: breaks()
    must(out['F2 one routine, five kinds of number']['wrong']==0 and out['F5 choose']['wrong']==0 and out['F7 motion with a bound on its own error']['wrong']==0)
    json.dump(out,open(sys.argv[1],'w'),indent=1,default=str)
