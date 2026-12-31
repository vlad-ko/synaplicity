import sys,time,json,random,subprocess,resource,logging,statistics as st; logging.disable(30); sys.setrecursionlimit(10**6)
from case import V; from portfolio import portfolio; from postmortems import ALL,build; import ordering
ms=lambda t:round((time.perf_counter()-t)*1e3,2)
def get(spec):
    if spec.split('@')[0] in ALL: return build(spec.split('@')[0])
    if spec.startswith('otel'): from families import otel; return otel(int(spec[4:]),0)
    k,l,s=map(int,spec.split('-')); return portfolio(k,l,s)
def order(c,how,seed=0):
    a=list(c['unknowns']); r=a[:]; random.Random(seed+5).shuffle(r); t=time.perf_counter()
    if how=='manual': return a,0
    if how in('random','dynamic'): return r,0
    d=dict(c,unknowns=r); o=(ordering.tree if how=='learned-1' else ordering.improved)(d); return o,ms(t)
def view(c,spec=''): return V('public' if 'public' in c['branches'] else 'main',known=int(spec.split('@')[1]) if '@' in spec else None)
def compile_(spec,how,seed):
    from engine import Engine
    c=get(spec); o,plan=order(c,how,int(seed)); e=Engine(c,'view',reorder=how=='dynamic',order=o); v=view(c,spec); t=time.perf_counter(); r=e.verdict(v,c['conclusions'][0]); f=ms(t); W=e.sets(v)[0]
    t=time.perf_counter(); g=random.Random(1); us=g.sample(c['unknowns'],10); [e.partition(v,[u,['not',u]]) for u in us]; return dict(unknowns=len(c['unknowns']),plan_ms=plan,compile_ms=f,nodes=len(W),split_ms=round(ms(t)/10,3),worlds=str(r['worlds']))
def corrections(spec,mode,how):
    c=get(spec); g=random.Random(3); ev=[r['id'] for r in c['log'] if r['kind']=='evidence']; v=view(c,spec); vs=[{**v,'aside':tuple(g.sample(ev,3))} for _ in range(30)]; q=c['conclusions'][0]; t=time.perf_counter(); o,_=order(c,how)
    if mode=='sat': from satengine import Sat; e=Sat(c)
    elif mode=='ganak': from ganakengine import Ganak; e=Ganak(c)
    else: from engine import Engine; e=Engine(c,mode,reorder=False,order=o)
    e.verdict(v,q); first=ms(t); ts=[]
    for x in vs: t=time.perf_counter(); e.verdict(x,q); ts.append(ms(t))
    return dict(first_ms=first,correction_ms=st.median(ts),worst_ms=max(ts),nodes=len(e.once[0]) if mode=='once' else None)
def stream(spec,how,_):
    """Thirty changes in a row, each answered. Total cost includes choosing and changing the order."""
    from engine import Engine; import dd.cudd as cudd
    c=get(spec); g=random.Random(4); ev=[r['id'] for r in c['log'] if r['kind']=='evidence']; v=view(c,spec); q=c['conclusions'][0]; aside=set(); adapt=work=0; base=None; n=[]; times=0; ans=[]
    # Every strategy but 'manual' starts from an arbitrary arrival order, as a store would.
    o,p=order(c,{'learned-once':'learned-2','manual':'manual'}.get(how,'random')); adapt+=p; start=o
    for i in range(30):
        x=g.choice(ev); aside^={x}; vv={**v,'aside':tuple(aside)}; t=time.perf_counter()
        if how=='relearn-always': o,_=order(c,'learned-2'); adapt+=ms(t); t=time.perf_counter()
        dyn=how=='dynamic-always' or (how=='experience' and base is None)
        e=Engine(c,'view',reorder=dyn,order=o); ans.append(str(e.verdict(vv,q))); W=e.sets(vv)[0]; k=ms(t); n.append(len(W))
        if how=='experience' and (base is None or len(W)>2*base): # reorganise when the structure has degraded, then remember the result
            t=time.perf_counter(); cudd.reorder(e.b); o=sorted(c['unknowns'],key=lambda u:e.b.level_of_var('u.'+u)); base=max(len(e.sets(vv)[0]),50); adapt+=ms(t); times+=1
        work+=k
        if i==0: first=k+adapt
    return dict(answer_ms=round(work,1),adapt_ms=round(adapt,1),total_ms=round(work+adapt,1),median_nodes=st.median(n),reorganised=times,first_answer_ms=round(first,1),answers=__import__('hashlib').md5(''.join(ans).encode()).hexdigest()[:10])
def why(spec,_,__):
    from satengine import Sat
    c=get(spec); S=Sat(c); out=[]
    for q in c['conclusions']:
        t=time.perf_counter(); r=S.breakers(view(c,spec),q)
        if r: out.append([q,len(r[0]),len(r[1]),ms(t)])
    return dict(why=out)
def partial(spec,budget,_):
    """What can be said when time runs out: the verdict is exact, the count becomes a floor."""
    from satengine import Sat
    c=get(spec); S=Sat(c); v=view(c,spec); a=S.assume(v); t=time.perf_counter(); w=S.verdict(v,c['conclusions'][0]); vm=ms(t); n=0; us=list(S.u.values()); end=time.perf_counter()+float(budget)
    poss=[u for u in us if S.sol.solve(a+[u])]; fixed=[u for u in us if u not in set(poss) or not S.sol.solve(a+[-u])]; fm=ms(t)
    sel=S.new()
    while time.perf_counter()<end and S.sol.solve(a+[sel]):
        m=set(S.sol.get_model()); n+=1; S.sol.add_clause([-sel]+[-u if u in m else u for u in us])
    return dict(verdict=w,verdict_ms=vm,settled=len(fixed),unknowns=len(us),settled_ms=fm,worlds_at_least=n,finished=time.perf_counter()<end)
FN=dict(compile=compile_,corrections=corrections,stream=stream,why=why,partial=partial)
def run(fn,*a,limit=20):
    try: p=subprocess.run([sys.executable,__file__,fn,*map(str,a)],capture_output=True,text=True,timeout=limit); r=json.loads(p.stdout) if p.returncode==0 else dict(end='memory' if 'emory' in p.stderr else 'error '+p.stderr[-150:])
    except subprocess.TimeoutExpired: r=dict(end='timeout')
    r=dict(fn=fn,args=list(a),**r); print(json.dumps(r),flush=True); return r
if __name__=='__main__':
    if len(sys.argv)>1: resource.setrlimit(resource.RLIMIT_AS,(4<<30,)*2); print(json.dumps(FN[sys.argv[1]](*sys.argv[2:]))); sys.exit()
    for s in ALL: print(json.dumps(dict(fn='width',args=[s],width=ordering.width(build(s)),unknowns=len(build(s)['unknowns']))))
    H=('manual','dynamic','learned-1','learned-2','random')
    for s in ALL:
        for h in H:
            for d in range(20 if h=='random' else 3 if h!='manual' else 1): run('compile',s,h,d)
        for m in('view','once','sat','ganak'): run('corrections',s,m,'manual')
        run('why',s,'-','-')
    for links in(0,2,6):
        for h in H:
            for k in(1,2,4,8,16,32):
                if k==1 and links: continue
                R=[run('compile',f'{k}-{links}-{d}',h,d) for d in range(2)]
                if all('end' in r for r in R): break
        for k in(2,8,32):
            print(json.dumps(dict(fn='width',args=[f'{k}-{links}-0'],width=ordering.width(portfolio(k,links,0)))),flush=True); run('partial',f'{k}-{links}-0',2,'-')
    for h in('learned-1','learned-2','dynamic'):
        for n in(120,240,480): [run('compile',f'otel{n}',h,d) for d in range(3)]
    for s in('aws@157','aws@342','aws@436','cloudflare@125','cloudflare@157','hawaii@24480'):
        for h in H:
            for d in range(20 if h=='random' else 3 if h!='manual' else 1): run('compile',s,h,d)
        for m in('view','once','sat','ganak'): run('corrections',s,m,'manual')
        run('why',s,'-','-',limit=60)
    for s in('8-2-0','8-2-1','4-6-0','4-6-1','otel240'):
        for h in('manual','learned-once','experience','relearn-always','dynamic-always'): run('stream',s,h,'-',limit=60)
        run('corrections',s,'once','manual')
