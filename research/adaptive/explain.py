"""Compact explanations. Compare ways of answering 'what would break this conclusion?' without listing everything.
list     every minimal breaker, by the solver
dual     every minimal support set; the breakers are exactly the sets that hit all of them
diagram  one decision diagram over the records, true when the conclusion still stands. Lossless and directly queryable
smallest one smallest breaker read directly off the diagram, as a cheapest path
top      the ten smallest, found by listing support sets first"""
import sys,os,time,json,subprocess,random,logging; logging.disable(30); sys.setrecursionlimit(10**6)
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','possibility'))
from case import load,V; from engine import Engine; from satengine import Sat; from postmortems import build
from itertools import combinations
from pysat.examples.hitman import Hitman
ms=lambda t:round((time.perf_counter()-t)*1e3,2)
def pairs(n,shape):
    """Adversarial. 'ands': n required pairs, either record of each will do. 'both': that, or n alternative pairs where both are needed."""
    if shape=='tangled': # records joined at random: for each of 1.5n pairs, at least one must stand
        g=random.Random(n); P=set()
        while len(P)<int(1.5*n): P.add(tuple(sorted(g.sample(range(n),2))))
        ev=[dict(id=f'a{i}',kind='evidence',known=0,says=True) for i in range(n)]; rules=[]
        for k,(i,j) in enumerate(sorted(P)):
            for x in(i,j): rules.append(dict(id=f'r{k}-{x}',kind='rule',known=0,when=[f'@a{x}'],**{'for':f'need{k}'}))
        rules.append(dict(id='all',kind='rule',known=0,when=[f'=need{k}' for k in range(len(P))],**{'for':'C'})); return load(dict(unknowns=['go'],log=ev+rules))
    U=['go']+[f'p{i}' for i in range(n)]; ev=[]; rules=[]
    e=lambda i:ev.append(dict(id=i,kind='evidence',known=0,says=True)); r=lambda i,f,*w:rules.append(dict(id=i,kind='rule',known=0,when=list(w),**{'for':f}))
    for i in range(n):
        for s in 'ab': e(f'{s}{i}'); r(f'r{s}{i}',f'need{i}',f'@{s}{i}')
    r('all','C',*[f'=need{i}' for i in range(n)])
    if shape=='both':
        for i in range(n):
            for s in 'cd': e(f'{s}{i}')
            r(f'alt{i}','C',f'@c{i}',f'@d{i}')
    return load(dict(unknowns=U,log=ev+rules))
def get(spec): return build(spec) if spec in('aws','cloudflare','hawaii') else pairs(int(spec.split('-')[1]),spec.split('-')[0])
def view(c): return V('public') if 'public' in c['branches'] else V()
def diagram(c,q):
    e=Engine(c,'view'); v=view(c); recs=[r for r in e.force(v) if r['kind'] in('evidence','rule')]; b=e.b; b.declare(*['s.'+r['id'] for r in e.all])
    W,S=e.build(recs,lambda r:b.var('s.'+r['id']) if r['kind']=='evidence' else b.true)
    return e,b.forall(['u.'+u for _,u in e.un],~W|S[q]),[r['id'] for r in recs if r['kind']=='evidence']
def smallest(b,N):
    """Fewest records to remove. Taking a 'removed' edge costs one, a 'kept' edge or a skipped record costs nothing."""
    memo={}
    def go(u,neg):
        if u==b.true or u==b.false: return (0,()) if (u==b.false)!=neg else (float('inf'),())
        k=(int(u),neg)
        if k not in memo:
            g=neg^u.negated; hi,lo=go(u.high,g),go(u.low,g); memo[k]=min(hi,(lo[0]+1,lo[1]+(u.var[2:],)))
        return memo[k]
    return go(N,False)
def work(spec,q,how):
    c=get(spec); v=view(c); t=time.perf_counter()
    if how=='list': br,su=Sat(c).breakers(v,q); return dict(answers=len(br),items=sum(map(len,br)),ms=ms(t))
    if how in('dual','diagram','top','smallest'):
        e,N,ev=diagram(c,q); b=e.b; built=ms(t)
        if how=='smallest': t2=time.perf_counter(); n,x=smallest(b,N); return dict(size=n,example=sorted(x)[:8],ms=ms(t),search_ms=ms(t2))
        if how=='diagram':
            nodes=len(N); t=time.perf_counter(); g=random.Random(0); k=1000
            for _ in range(k): x=set(g.sample(ev,3)); b.let({'s.'+i:i not in x for i in ev},N)
            one=[i for i in ev if b.let({'s.'+j:j!=i for j in ev},N)==b.false]
            return dict(nodes=nodes,records=len(ev),ms=built,query_us=round(ms(t)*1e3/(k+len(ev)),1),single_points=len(one))
        su={frozenset(u for u,_ in p) for p in e.primes(N)}
        if how=='dual': return dict(answers=len(su),items=sum(map(len,su)),ms=ms(t))
        out=[]
        with Hitman(bootstrap_with=[sorted(x) for x in su],solver='g4',htype='sorted') as h:
            for x in h.enumerate():
                out.append(sorted(x))
                if len(out)==10: break
        return dict(answers=len(out),sizes=[len(x) for x in out],ms=ms(t),first=out[:3])
def agree():
    """On cases small enough to list, all four must describe the same thing."""
    n=0
    for spec in('cloudflare','hawaii','ands-4','both-3'):
        c=get(spec); v=view(c); S=Sat(c)
        for q in c['conclusions']:
            r=S.breakers(v,q)
            if not r: continue
            br,su=r; e,N,ev=diagram(c,q); b=e.b
            assert {frozenset(u for u,_ in p) for p in e.primes(N)}==su
            for k in range(4):
                for x in combinations(ev,k):
                    x=set(x); stands=b.let({'s.'+i:i not in x for i in ev},N)==b.true
                    assert stands==(not any(y<=x for y in br))==any(not s&x for s in su)
            k,x=smallest(b,N); assert k==len(x)==min(map(len,br)) and frozenset(x) in br
            n+=1
    return n
if __name__=='__main__':
    if len(sys.argv)>1: print(json.dumps(work(*sys.argv[1:]))); sys.exit()
    print(json.dumps(dict(check='all methods agree',conclusions=agree())),flush=True)
    jobs=[('aws',q) for q in('dns-broke-dynamodb','dynamodb-explains-all','one-chain-from-dns','leases-block-launches','health-checks-cause-errors')]+[('cloudflare','file-is-the-cause')]+[(f'{s}-{n}','C') for s in('ands','both') for n in(5,8,12,20,40)]+[(f'tangled-{n}','C') for n in(20,40,60,80)]
    for spec,q in jobs:
        for how in('list','dual','diagram','smallest','top'):
            try: p=subprocess.run([sys.executable,__file__,spec,q,how],capture_output=True,text=True,timeout=150 if spec=='aws' else 20); r=json.loads(p.stdout) if p.returncode==0 else dict(end=p.stderr[-120:])
            except subprocess.TimeoutExpired: r=dict(end='timeout')
            print(json.dumps(dict(case=spec,conclusion=q,how=how,**r)),flush=True)
