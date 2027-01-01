"""U3 in four domains, U6 and U7. python3 experiments.py results/results.json"""
import json,os,random,sys,time
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../scale',here+'/../planner',here+'/../common']
from status import Uncertain
from silence import Log
out={}
def put(k,v): out[k]=v; print(k,json.dumps(v),flush=True)
def four():
    rows=[]
    for c in json.load(open(here+'/domains.json')):
        m=json.load(open(f"{here}/../common/domains/{c['domain']}.json")); m={k:v for k,v in m.items() if k not in('questions','about')}; S=Uncertain(m,c['arrived']+c['missing']); g=S.status(c['ask'],c['evidence']); rows.append(dict(domain=c['domain'],ask=c['ask'],missing=c['missing'],got=g,right=g==c['expect']))
    put('U3 four domains',dict(right=sum(r['right'] for r in rows),of=len(rows),rows=rows))
class Scan:
    """Every record of the source, hour by hour, written separately."""
    def __init__(s,rep,rev,cl,pol):
        s.r={}; s.v={}; s.c={}; s.p=pol; src={}
        for x in rep: s.r.setdefault(x[1],[]).append(x); src[x[0]]=x[1]
        for x in rev: s.v.setdefault(src[x[0]],[]).append(x)
        for x in cl: s.c.setdefault(x[1],[]).append(x)
    def any(s,source,a,b,day,who,at):
        R=[x for x in s.r.get(source,[]) if x[3]<=day and x[4] in(0,who)]; ids={x[0] for x in R}; V=[x for x in s.v.get(source,[]) if x[0] in ids and x[2]<=day]; full={'reports':set(),'reversals':set()}; b=min(b,at); need=set(range(a,b+1)); low=min([x[2] for x in R if a<=x[2]<=b],default=a)
        for c in s.c.get(source,[]):
            if c[5]>day or c[6] is not None and c[6]<=day: continue
            late=any(c[3]<=x[2]<=c[4] and x[3]>c[5] for x in R) if c[2]=='reports' else any(c[3]<=x[1]<=c[4] and x[2]>c[5] for x in V)
            if not late: full[c[2]].update(range(max(c[3],low if c[2]=='reversals' else a),min(c[4],at if c[2]=='reversals' else b)+1))
        unsure=bool(need-full['reports']) or any(p[0]==source and p[3] not in(0,who) and p[1]<=b and p[2]>=a for p in s.p)
        for x in R:
            if a<=x[2]<=b:
                m=sorted((y[1],y[3]) for y in V if y[0]==x[0] and y[1]<=at); since,on=m[-1] if m else (x[2]-1,1)
                if set(range(since+1,at+1))-full['reversals']: unsure=True
                elif on: return 'present'
        return 'unknown' if unsure else 'absent'
def million(sources=1000,per=1000,hours=5*365*24,seed=5):
    r=random.Random(seed); rep=[]; rev=[]; cl=[]; i=0
    for s in range(sources):
        for _ in range(per):
            t=r.randrange(hours); k=t+(r.randrange(48) if r.random()<.95 else r.randrange(5000)); rep.append((i,s,t,k,1 if s%10==0 and r.random()<.3 else 0))
            if r.random()<.1: d=t+r.randrange(300); rev.append((i,d,d+r.randrange(100),0)); 
            if r.random()<.02 and rev[-1:] and rev[-1][0]==i: d=rev[-1][1]+1+r.randrange(300); rev.append((i,d,d+r.randrange(100),1))
            i+=1
        for w in range(0,hours,168): # weekly claims that overlap by a day. One in fifty never comes
            for kind in('reports','reversals'):
                if r.random()<.98: k=w+192+r.randrange(72); cl.append((len(cl),s,kind,w,w+192,k,None if r.random()<.99 else k+r.randrange(2000)))
    pol=[(s,0,hours,1) for s in range(0,sources,10)]; t=time.perf_counter(); L=Log(rep,rev,cl,pol); load=time.perf_counter()-t; S=Scan(rep,rev,cl,pol); ms=[]; rd=[]; slow=[]; bad=0; A={}
    per_source={s:per+sum(1 for c in S.c[s])+len(S.v.get(s,[])) for s in range(sources)}
    for n in range(2000):
        s=r.randrange(sources); a=r.randrange(hours-200); b=a+r.choice([1,24,168]); day=min(hours,b+r.choice([0,100,400,20000])); 
        if n%2: x=r.choice(S.r[s]); a=max(0,x[2]-3); b=a+6; day=x[3]+r.choice([0,5,500,9000])
        who=r.choice([1,2]); at=min(day,b+r.choice([0,24,400])); L.read=0; t=time.perf_counter(); g,_=L.any([s],a,b,day,who,at); ms.append(1000*(time.perf_counter()-t)); rd.append(L.read/per_source[s]); A[g]=A.get(g,0)+1; t=time.perf_counter(); w=S.any(s,a,b,day,who,at); slow.append(1000*(time.perf_counter()-t)); bad+=g!=w
    q=lambda v,p:round(sorted(v)[int(p*len(v))-1],4); put('U6 a million reports',dict(reports=len(rep),reversals=len(rev),claims=len(cl),load_s=round(load,1),questions=len(ms),differs_from_scan=bad,answers=A,share_read_median=q(rd,.5),share_read_worst=q(rd,1),median_ms=q(ms,.5),p95_ms=q(ms,.95),slowest_ms=q(ms,1),scan_median_ms=q(slow,.5)))
def one(n,look,gaps,seed,x):
    from world import company,incident
    m=company(n); T,v,root=incident(m,seed,look); r=random.Random(seed); ids=sorted(m['evidence']); miss=set(r.sample(ids,gaps)); ev=[i for i in ids if i not in miss]; S=Uncertain(m,['down'+i[3:] for i in ids]); x=root if x<0 else r.sample(range(n),40)[x]
    t=time.perf_counter(); a=S.ask(f'broken{x}',ev); first=time.perf_counter()-t
    if a!='open': return dict(kind=a)
    t=time.perf_counter(); k=S.status(f'broken{x}',ev); return dict(kind=k,ask_ms=round(1000*first),status_ms=round(1000*(time.perf_counter()-t)))
def seven(seeds=(1,2,3)):
    """Each question in its own process, so one slow question can't hide the rest."""
    from attempt import attempt
    for n,look,gaps in((100,40,10),(1000,150,50)):
        ms=[]; K={}; stopped=0; closed=0
        for seed in seeds:
            for x in range(-1,14):
                a=attempt(one,n,look,gaps,seed,x,seconds=10,memory=3<<30); v=a['verdict']
                if not v: stopped+=1; continue
                if 'status_ms' not in v: closed+=1; continue
                ms.append(v['status_ms']); K[v['kind']]=K.get(v['kind'],0)+1
        ms.sort(); put(f'U7 {n} services, {gaps} gaps',dict(open=len(ms),already_settled=closed,stopped_at_10_s=stopped,kinds=K,median_ms=ms and ms[len(ms)//2],slowest_ms=ms and ms[-1]))
def false_claim():
    """Predicted failure 1. The source says it is complete. It isn't, and the missing report comes late or never."""
    claim=[(0,'a','reports',0,10,1,None)]; quiet=Log([],[],claim); late=Log([(0,'a',5,20,0)],[],claim); ask=lambda L,day:L.any(['a'],0,10,day,1,10)[0]
    put('Predicted failure: a false claim',dict(truth='a report exists',never_arrives=ask(quiet,30),before_it_arrives=ask(late,19),after_it_arrives=ask(late,20)))
if __name__=='__main__':
    four(); false_claim(); seeds=tuple(int(x) for x in sys.argv[2:]) or(1,2,3); million(seed=seeds[0]); seven(seeds); json.dump(out,open(sys.argv[1],'w'),indent=1)
