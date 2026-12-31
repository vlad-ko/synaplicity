import sys,time,json,random,subprocess,resource,logging; logging.disable(30); sys.setrecursionlimit(10**6)
from concurrent.futures import ThreadPoolExecutor
def worker(fam,n,eng,seed):
    resource.setrlimit(resource.RLIMIT_AS,(5<<30,)*2)
    from families import F; from case import V; c=F[fam](n,seed); g=random.Random(99); out=dict(unknowns=len(c['unknowns']),records=len(c['log']))
    def say(**k): out.update(k); print(json.dumps(out),flush=True)
    bdd=eng.split('-')[0] in('view','once')
    if bdd:
        from engine import Engine as K; mk=lambda:K(c,eng.split('-')[0],reorder=not eng.endswith('fixed'))
    elif eng=='sat': from satengine import Sat as K; mk=lambda:K(c)
    else: from ganakengine import Ganak as K; mk=lambda:K(c)
    say(); t=time.perf_counter(); e=mk(); r=e.verdict(V(),'C'); say(first_ms=(time.perf_counter()-t)*1e3,answer=str(r)[:200])
    if bdd:
        W,S=e.sets(V()); say(nodes=len(W),nodes_once=len(e.once[0]) if e.once else None)
    us=g.sample(c['unknowns'],10) # drawn for every engine so all see the same corrections
    if eng!='sat':
        t=time.perf_counter()
        for u in us:
            if eng=='ganak': a=e.assume(V()); e.count(a+[e.u[u]]); e.count(a+[-e.u[u]])
            else: e.partition(V(),[u,['not',u]])
        say(split10_ms=(time.perf_counter()-t)*1e3)
    ev=[r['id'] for r in c['log'] if r['kind']=='evidence']; ts=[]; sig=[]
    for _ in range(30):
        v=V(aside=g.sample(ev,3)); t=time.perf_counter(); r=e.verdict(v,'C'); ts.append((time.perf_counter()-t)*1e3); sig.append(r if isinstance(r,str) else r['verdict'])
    ts.sort(); import hashlib; say(correction_ms=ts[15],correction_max_ms=ts[-1],verdicts=hashlib.md5(str(sig).encode()).hexdigest()[:8],done=True)
if __name__=='__main__':
    if len(sys.argv)>2: worker(sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4])); sys.exit()
    LIM=30; only=sys.argv[1].split(',') if len(sys.argv)==2 else None; sizes=dict(shared=[20,40,100,400,2000],otel=[60,120,240,480],weak=[20,40,60,80,100],adversarial=[20,40,60,80,100],parity=[20,40,60,80,100])
    def chain(a):
        fam,eng=a
        for n in sizes[fam]:
            good=0
            for seed in range(3):
                try: p=subprocess.run([sys.executable,__file__,fam,str(n),eng,str(seed)],capture_output=True,text=True,timeout=LIM); o=p.stdout; end='ok' if p.returncode==0 else 'crash/memory'
                except subprocess.TimeoutExpired as x: o=(x.stdout or b'').decode(); end='timeout'
                r=json.loads(o.strip().split('\n')[-1]) if o.strip() else {}
                good+='first_ms' in r; print(json.dumps(dict(family=fam,n=n,engine=eng,seed=seed,end=end,**r)),flush=True)
            if not good: break
    with ThreadPoolExecutor(2) as ex: list(ex.map(chain,[(f,e) for f in sizes for e in('view','view-fixed','once','once-fixed','sat','ganak') if not only or e in only or f in only]))
