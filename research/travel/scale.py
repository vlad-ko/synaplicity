"""S3 and S4: silence inside evidence selection at size, against a full scan written separately. python3 scale.py results/scale.json seed seed ..."""
import json,random,sys,time
from silent import Silent,Selector,Memory
from silence import Log
import importlib.util,os
spec=importlib.util.spec_from_file_location('u',os.path.dirname(os.path.abspath(__file__))+'/../uncertainty/experiments.py'); u=importlib.util.module_from_spec(spec); spec.loader.exec_module(u); Scan=u.Scan
H=2000
def world(seed,tenants=40,atoms=2000,rules=6000,sources=30,quiets=60):
    r=random.Random(seed); rep=[]; rev=[]; cl=[]; pol=[]; rows=[]; revs=[]; sil={}; i=n=0
    for t in range(tenants):
        names=[f'{t}/{x}' for x in range(sources)]
        for x in names:
            hidden=r.random()<.1
            if hidden: pol.append((x,0,H,1))
            for _ in range(r.choice([3,30,800])):
                w=r.randrange(H); k=w+(r.randrange(24) if r.random()<.97 else r.randrange(600)); rep.append((i,x,w,k,1 if hidden and r.random()<.3 else 0))
                if r.random()<.2: d=w+r.randrange(200); rev.append((i,d,d+r.randrange(50),0))
                i+=1
            for w in range(0,H,168):
                for kind in('reports','reversals'):
                    if r.random()<.95: cl.append((len(cl),x,kind,w,w+192,w+192+r.randrange(72),None))
        S=sil[t]={}
        for q in range(atoms+1,atoms+1+quiets): a=r.randrange(H-200); S[q]=(tuple(r.sample(names,r.choice([1,1,2]))),a,a+r.choice([6,24,168]))
        Q=list(S)
        for _ in range(rules):
            a,b=sorted(r.sample(range(1,atoms+1),2)) # earlier statements lead to later ones
            if r.random()<.9995: b=b-b%2+a%2 or a # even statements tend to hold, odd ones tend not to. Few rules cross over
            if a==b: continue
            z=r.random()
            if z<.02: a,b=0,b-b%2 or 2
            elif z<.04: a,b=a-a%2+1,0
            elif z<.05: a,b=r.choice(Q),(b-b%2 or 2 if r.random()<.99 else b) # quiet supports
            elif z<.0505: a,b=(a-a%2+1 if r.random()<.99 else a),r.choice(Q) # a report rules out
            rows.append((n,t,r.randrange(H),0 if r.random()<.97 else r.choice([1,2]),a,b))
            if r.random()<.03: revs.append((n,rows[-1][2]+r.randrange(1,500),0))
            n+=1
    return rep,rev,cl,pol,rows,revs,sil
class Full:
    """Every record of the tenant, every silence statement and every shared window, worked forward from scratch."""
    def __init__(s,w):
        rep,rev,cl,pol,rows,revs,s.sil=w; s.scan=Scan(rep,rev,cl,pol); s.rows={}; s.off=dict((i,k) for i,k,_ in revs); [s.rows.setdefault(x[1],[]).append(x) for x in rows]
    def ask(s,t,day,who,target,at):
        memo=getattr(s,'memo',None)
        if memo is None or memo[0]!=(t,day,who):
            clause=[({a} if a else set(),b) for i,_,k,w,a,b in s.rows[t] if k<=day and w in(0,who) and not s.off.get(i,day+1)<=day]
            cut={}
            for src,a,b in s.sil[t].values():
                for x in src: cut.setdefault(x,set()).update((a,b+1))
            for q,(src,a,b) in s.sil[t].items():
                cs={(x,p,c-1) for x in src for p,c in zip(sorted(cut[x]),sorted(cut[x])[1:]) if p>=a and c-1<=b}; clause.append((cs,q)); clause+=[({q},c) for c in cs]
            for x,ps in cut.items():
                ps=sorted(ps)
                for p,c in zip(ps,ps[1:]):
                    g=s.scan.any(x,p,c-1,day,who,at)
                    if g=='absent': clause.append((set(),(x,p,c-1)))
                    if g=='present': clause.append(({(x,p,c-1)},0))
            s.memo=memo=((t,day,who),clause)
        def close(more):
            seen=set(more); left=[(set(a)-seen,b) for a,b in memo[1]]; grow=True
            while grow:
                grow=False; rest=[]
                for a,b in left:
                    if a<=seen:
                        if b not in seen: seen.add(b); grow=True
                    else: rest.append((a,b))
                left=rest
            return seen
        base=close([])
        return 'conflict' if 0 in base else 'must' if target in base else 'ruled out' if 0 in close([target]) else 'open'
def trial(seed,questions=300):
    w=world(seed); rep,rev,cl,pol,rows,revs,sil=w; t=time.perf_counter(); X=Silent(rows,revs,Log(rep,rev,cl,pol),sil,H); load=time.perf_counter()-t; plain=Selector(Memory(rows,revs)); F=Full(w); r=random.Random(seed+1); per={}; [per.__setitem__(x[1],per.get(x[1],0)+1) for x in rows]; share=[]; ms=[]; slow=[]; bad=0; A={}; G={}; no=0; free=0; gms=[]
    for _ in range(questions):
        t=r.randrange(len(sil)); day=r.randint(H//2,H+600); who=r.choice([1,2]); g=r.randint(1,2060); z=time.perf_counter(); a,_,looked=X.ask(t,day,who,g); ms.append(1e3*(time.perf_counter()-z)); share.append(len(looked)/per[t]); z=time.perf_counter(); b=F.ask(t,day,who,g,H); slow.append(1e3*(time.perf_counter()-z)); bad+=a!=b; A[b]=A.get(b,0)+1
        X.linked=False; free+=X.ask(t,day,who,g)[0]!=b; X.linked=True
        if a=='open':
            z=time.perf_counter(); _,gaps=X.gaps(t,day,who,g); gms.append(1e3*(time.perf_counter()-z)); k='no gap could decide it alone' if not any(v!='open' for x in gaps.values() for v in x) else 'some gap could decide it'; G[k]=G.get(k,0)+1
    q=lambda v,p:round(sorted(v)[max(0,int(p*len(v))-1)],4); c=lambda s:sum(map(len,s.sum.core.values()))
    return dict(rules=len(rows),reports=len(rep),claims=len(cl),load_s=round(load,1),questions=questions,differs_from_scan=bad,differs_if_gaps_are_independent=free,answers=A,open_questions=G,share_median=q(share,.5),share_worst=q(share,1),median_ms=q(ms,.5),p95_ms=q(ms,.95),scan_median_ms=q(slow,.5),gaps_median_ms=gms and q(gms,.5),gaps_slowest_ms=gms and q(gms,1),conflict_records=c(X),conflict_records_without_silence=c(plain))
if __name__=='__main__':
    out={}
    for s in map(int,sys.argv[2:]): out[s]=trial(s); print(s,json.dumps(out[s]),flush=True)
    json.dump(out,open(sys.argv[1],'w'),indent=1)
