"""Z1 to Z4. python3 inputs.py results/inputs.jsonl"""
import json,os,random,resource,sys,time
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../planner',here+'/../common']
from shared import Graph,Question
import methods; from methods import by_sat,by_list,Sat,verdict,groups,size
import planner; from world import company,incident,plain
from attempt import attempt
out=open(sys.argv[1],'w')
def put(**k): out.write(json.dumps(k)+'\n'); out.flush(); print(k,flush=True)
def witness(Q,m,want_goal):
    """Ask for a world, fill in the rest, and replay it in plain code."""
    s=Sat(Q.g); s.put(Q.told+[Q.goal]); x=s.var[Q.goal]; w=s.solve([s.var[t] for t in Q.told]+[x if want_goal else -x],[])
    if w is None: return None
    T={n:False for n in m['unknowns']}; T.update(Q.fixed); g=Q.g
    for i in g.leaves:
        if i in s.var: T[g.tab[i]]=s.holds(s.var[i],w)
    return T
def go(m,q,solver):
    t=time.perf_counter(); Q=Question(Graph(),m,q); a=time.perf_counter(); cone=Q.g.cone(Q.told+[Q.goal]); u=groups(Q)[0][0]
    if solver: k=Sat(Q.g,solver); v=verdict(*by_sat(Q,k))
    else: way,_=planner.choose(Q); v=verdict(*(by_list(Q) if way=='list' else by_sat(Q)))
    b=time.perf_counter(); return v,a-t,b-a,len(cone),bin(u).count('1'),None if solver else way
def replay(m,q):
    """-> how many of the two possible worlds were found, and whether plain code accepts them"""
    Q=Question(Graph(),m,q); good=0; n=0
    if Q.g.op[Q.goal]=='const' or Q.clash: return 0,0
    for g in(True,False):
        T=witness(Q,m,g)
        if T is None: continue
        v=plain(m,T); n+=1; ev=all(v[(e['says'] if isinstance(e['says'],str) else e['says'][1]).split('@')[0]]==isinstance(e['says'],str) for e in m['evidence'].values()); good+=ev and v[q['ask']]==g
    return n,good
if __name__=='__main__':
    for n in(100,1000,10_000,100_000):
        m=company(n); 
        for seen in(20,200,2000):
            if seen>n: continue
            for s in range(3):
                T,v,root=incident(m,s,seen)
                for what,x in(('a real cause',root),('a bystander',random.Random(s).randrange(n))):
                    q=dict(ask=f'broken{x}',evidence=list(m['evidence'])); r=attempt(go,m,q,None,seconds=60,memory=6<<30); z=attempt(go,m,q,'glucose4',seconds=60,memory=6<<30)
                    if r['verdict'] is None: put(test='company',n=n,seen=seen,seed=s,what=what,error=r['error'],ms=r['ms']); continue
                    a,read,solve,cone,reach,way=r['verdict']; true=T[f'broken{x}']; fine=not(a=='must' and not true or a=='ruled out' and true or a=='contradiction'); w=attempt(replay,m,q,seconds=60,memory=6<<30)['verdict']; put(test='company',n=n,variations=f'2^{n}',seen=seen,seed=s,what=what,answer=a,fits_truth=fine,second_solver=z['verdict'] and z['verdict'][0]==a,worlds_replayed=w,read_ms=round(1000*read,1),answer_ms=round(1000*solve,1),parts=cone,reaches=reach,way=way,mib=r['rss_mib'])
    for n in(100,300,1000,3000): # one limit across everything
        for limit in(False,True):
            m=company(n); T,v,root=incident(m,1,20); q=dict(ask=f'broken{root}',evidence=list(m['evidence']))
            if limit: m['evidence']['few']=dict(says=['<=',['count',*m['unknowns']],2]); q['evidence']=q['evidence']+['few']
            r=attempt(go,m,q,None,seconds=60,memory=6<<30); put(test='at most two causes' if limit else 'no limit',n=n,answer=r['verdict'] and r['verdict'][0],ms=round(r['ms'],1),mib=r['rss_mib'],error=r['error'])
    for n in(100,200,300,400,600,1000,5000): # everything constrains everything
        for ratio in(3.0,4.2):
            row=[]
            for s in range(3):
                r=random.Random(f'{n}{ratio}{s}'); xs=[f'x{i}' for i in range(n)]; T={x:r.random()<.5 for x in xs}; ev={}
                while len(ev)<int(ratio*n):
                    a=r.sample(xs,3); c=[(x,r.random()<.5) for x in a]
                    if any(T[x]==b for x,b in c): ev[f'e{len(ev)}']=dict(says=['or',*[x if b else ['not',x] for x,b in c]])
                m=dict(steps=0,unknowns={x:'bool' for x in xs},rules={},evidence=ev); q=dict(ask='x0',evidence=list(ev)); z=attempt(go,m,q,None,seconds=60,memory=6<<30); a=z['verdict'] and z['verdict'][0]; row.append([a or z['error'],round(z['ms']),a is None or not(a=='must' and not T['x0'] or a=='ruled out' and T['x0'] or a=='contradiction')])
            put(test='tangle',n=n,ratio=ratio,runs=row)
