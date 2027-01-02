"""P1 to P5 and W2 to W4. python3 explore.py 400 [first seed] [results file]"""
import itertools,json,random,sys,time
from reasons import Reasons,Live
def layered(r,layers,width,records,loops=.05,most=3,into=2):
    """Statements in layers. Each rests on a few from the layers just below, and sometimes on a record. Some reasons point back up."""
    R=Reasons(); E=[f'e{i}' for i in range(records)]; S=[[f's{a}.{b}' for b in range(width)] for a in range(layers)]
    for a in range(layers):
        for x in S[a]:
            for _ in range(r.randint(1,into)):
                low=[y for z in S[max(0,a-3):a] for y in z] or E; b=r.sample(low,min(len(low),r.randint(1,most)))
                if r.random()<.25: b[0]=r.choice(E)
                R.add(x,b)
            if r.random()<loops and a+1<layers: R.add(x,[r.choice(S[min(layers-1,a+r.randint(0,3))])])
    return R,E,S
def plain(R,on):
    """The reference: sweep every reason until nothing changes."""
    have={R.id[x] for x in on if x in R.id}; grow=True
    while grow:
        grow=False
        for h,b in zip(R.head,R.body):
            if h not in have and all(x in have for x in b): have.add(h); grow=True
    return have
def small(count,start):
    T=dict(cases=0,holds=0,P1_wrong=0,P2_wrong=0,breaks_wrong=0,builds_wrong=0,P4_wrong=0,live_wrong=0,live_checks=0,counting_wrong=0,counting_checks=0,harmless_alone_but_not_together=0)
    for seed in range(start,start+count):
        r=random.Random(seed); R,E,S=layered(r,r.randint(1,5),r.randint(1,4),r.randint(3,8),loops=.3); g=r.choice(S[-1]); on=[e for e in E if r.random()<.75]; off=[e for e in E if e not in on]; G=R.id[g]; h=lambda x:G in plain(R,x); T['cases']+=1; base=h(on)
        if base!=R.holds(g,on): raise SystemExit('close is wrong')
        if base:
            T['holds']+=1; want=[e for e in on if e in R.id and not h([x for x in on if x!=e])]; T['P1_wrong']+=sorted(R.without(g,on))!=sorted(want); use=[e for e in on if e in R.id]; k=next((k for k in range(1,len(use)+1) if any(not h([x for x in on if x not in c]) for c in itertools.combinations(use,k))),None); b=R.breaks(g,on); T['breaks_wrong']+=(len(b) if b is not None else None)!=k or b is not None and h([x for x in on if x not in b]); T['harmless_alone_but_not_together']+=not want
        else:
            want=[e for e in off if h([*on,e])]; T['P2_wrong']+=sorted(R.would(g,on,off))!=sorted(want); T['P4_wrong']+=R.hopeless(g,on,off)!=(not h(E)); k=next((k for k in range(1,len(off)+1) if any(h([*on,*c]) for c in itertools.combinations(off,k))),None); b=R.builds(g,on,off); T['builds_wrong']+=(None if b is None else len(b))!=k or b is not None and not h([*on,*b])
        L=Live(R,on); now=set(on); C=Counting(R,on)
        for _ in range(6):
            e=r.choice(E); now^={e}; L.set(e,e in now); C.set(e,e in now); w=plain(R,now); T['live_checks']+=1; T['live_wrong']+=L.have-{R.id[e] for e in E if e in R.id}!=w-{R.id[e] for e in E if e in R.id}; T['counting_checks']+=1; T['counting_wrong']+=C.have!=w
    return T
class Counting:
    """The common shortcut: count the live reasons for each statement and delete it when none is left."""
    def __init__(s,R,on):
        s.R=R; s.on=set(); s.have=set(); s.c=[0]*len(R.name)
        for x in on: s.set(x,True)
    def set(s,x,on):
        R=s.R; i=R.n(x); s.c+= [0]*(len(R.name)-len(s.c)); d=1 if on else -1
        if on==(i in s.on): return
        (s.on.add if on else s.on.discard)(i); s.bump(i,d)
    def bump(s,i,d):
        todo=[(i,d)]
        while todo:
            i,d=todo.pop(); s.c[i]+=d
            if (s.c[i]>0)==(i in s.have): continue
            up=i not in s.have
            for r in s.R.out[i]:
                if all(x in s.have or x==i for x in s.R.body[r]): todo.append((s.R.head[r],1 if up else -1))
            (s.have.add if up else s.have.discard)(i)
def minimal(R,goal,on,limit=20000):
    """Carrying the minimal reasons themselves. Gives up past a limit."""
    got=R.close(on); L={}; sw={R.id[x] for x in on if x in R.id}
    for i in sorted(got,key=got.get):
        if i in sw: L[i]={frozenset([i])}; continue
        have=set()
        for r in R.into[i]:
            if all(x in L for x in R.body[r]):
                parts=[L[x] for x in R.body[r]]; n=1
                for p in parts: n*=len(p)
                if n>limit*20: return None
                have|={frozenset().union(*c) for c in itertools.product(*parts)}
        have={a for a in have if not any(b<a for b in have)} if len(have)<3000 else have
        if len(have)>limit: return None
        L[i]=have
    return len(L[R.id[goal]])
ms=lambda t:round(1000*(time.perf_counter()-t),2)
def first(R,g,on,offers,known):
    """What a person or an agent sees first. Everything else is a reference to open."""
    near=R.near(g); got=R.close(on,near); ok=R.id[g] in got; out=dict(claim=g,holds=ok,rests_on=dict(records=sum(R.name[i] in known for i in got),statements=sum(R.name[i] not in known for i in got)))
    if ok:
        f=R.without(g,on); out['fragile']=dict(count=len(f),first=f[:3]); ch=R.without(g,on,'statements'); out['stages']=dict(count=len(ch),first=ch[:1],last=ch[-2:-1])
        if not f: b=R.breaks(g,on); out['only_together']=dict(count=len(b),first=b[:3])
    else:
        w=R.would(g,on,offers); out['one_check_would_do']=dict(count=len(w),first=w[:3])
        if R.hopeless(g,on,offers): out['further_records']='none of the records we could still get would establish it'
    out['open']=['stages','records','reasons']; return out
def large(seeds):
    out=[]
    for seed in seeds:
        for layers,width,records in((10,20,300),(100,20,1000),(1000,20,3000),(5000,20,3000)):
            r=random.Random(seed*7+layers); R,E,S=layered(r,layers,width,records); on=[e for e in E if r.random()<.93]; off=[e for e in E if e not in set(on)]; row=dict(seed=seed,layers=layers,statements=layers*width,reasons=len(R.body),records=records)
            got=R.close(on); hold=[x for a in S[-max(1,layers//10):] for x in a if R.id[x] in got]; fail=[x for a in S[-max(1,layers//10):] for x in a if R.id[x] not in got]; row['holding_near_the_top']=len(hold)
            for name,pool in(('holds',hold),('fails',fail)):
                if not pool: continue
                g=r.choice(pool); t=time.perf_counter(); R.near(g); z={}
                if name=='holds':
                    t=time.perf_counter(); f=R.without(g,on); z['one_pass_ms']=ms(t); z['rounds']=R.rounds; z['fragile']=len(f); sample=[x for x in on if x in R.id]; sample=sample if layers<=1000 else r.sample(sample,60); t=time.perf_counter(); near=R.near(g); G=R.id[g]; w=[e for e in sample if G not in R.close([x for x in on if x!=e],near)]; z['one_at_a_time_ms']=ms(t); z['checked']=len(sample); z['P1_wrong']=sorted(w)!=sorted(set(f)&set(sample))
                    t=time.perf_counter(); z['group']=None; fixed=()
                    from attempt import attempt
                    a=attempt(grp,seed,layers,width,records,g,seconds=20,memory=3<<30); z['group']=a['verdict'] or a['error']
                else:
                    t=time.perf_counter(); f=R.would(g,on,off); z['one_pass_ms']=ms(t); z['would_do']=len(f); near=R.near(g); G=R.id[g]; sample=[x for x in off if x in R.id]; w=[e for e in sample if G in R.close([*on,e],near)]; z['P2_wrong']=sorted(w)!=sorted(f); z['hopeless']=R.hopeless(g,on,off)
                a=first(R,g,on,off,set(E)); z['first_answer_bytes']=len(json.dumps(a,separators=(',',':'))); row[name]=z
            # withdrawal
            L=Live(R,on); T=[]; n=[]; bad=0
            for _ in range(200 if layers<5000 else 60): e=r.choice(on); t=time.perf_counter(); L.set(e,False); T.append(1000*(time.perf_counter()-t)); n.append(L.touched); L.set(e,True)
            e=r.choice(on); L.set(e,False); bad=L.have!=set(R.close([x for x in on if x!=e])); t=time.perf_counter(); R.close(on); q=sorted(T); row['withdrawal']=dict(live_ms_median=round(q[len(q)//2],3),live_ms_p95=round(q[int(.95*len(q))],2),live_ms_worst=round(q[-1],2),from_scratch_ms=ms(t),touched_median=sorted(n)[len(n)//2],touched_worst=max(n),wrong=bad); out.append(row); print(json.dumps(row),flush=True)
    return out
def grp(seed,layers,width,records,g):
    """The smallest group, without the switches that would do it alone: individually harmless, together not."""
    r=random.Random(seed*7+layers); R,E,S=layered(r,layers,width,records); on=[e for e in E if r.random()<.93]; alone=R.without(g,on); t=time.perf_counter(); b=R.breaks(g,on,fixed=alone); return dict(ms=ms(t),harmless_alone=None if b is None else len(b))
def explosion():
    out={}
    for d in(2,4,8,12,16,20,1000):
        R=Reasons(); on=[]
        for a in range(d):
            for k in 'xy': on.append(f'{k}{a}'); R.add(f's{a}',([f's{a-1}'] if a else [])+[f'{k}{a}'])
        out[d]=dict(minimal_reasons=minimal(R,f's{d-1}',on) if d<=20 else None,reasons_in_graph=len(R.body))
    return out
if __name__=='__main__':
    import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../planner')
    k=int(sys.argv[1]); z=int(sys.argv[2]) if sys.argv[2:] else 0; a=small(k,z); print(json.dumps(a)); e=explosion(); print(json.dumps(e))
    if sys.argv[3:]: b=large([z,z+1,z+2]); json.dump(dict(small=a,explosion=e,large=b),open(sys.argv[3],'w'),indent=1)
    sys.exit(any(a[x] for x in('P1_wrong','P2_wrong','P4_wrong','breaks_wrong','builds_wrong','live_wrong')))
