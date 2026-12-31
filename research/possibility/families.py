"""Scaling workloads. Every case is consistent by construction: a hidden world is drawn first and observations are read from it."""
import random, yaml, os
from case import load
def lit(u,b): return u if b else ['not',u]
def finish(U,ev,rules):
    log=[dict(id='e%d'%i,kind='evidence',known=0,says=s) for i,s in enumerate(ev)]
    log+=[dict(id='q%d'%i,kind='rule',known=0,when=w,**{'for':c}) for i,(c,w) in enumerate(rules)]
    return load(dict(unknowns=U,log=log))
def shared(n,seed=0):
    """Tree of small components. Each depends only on its parent."""
    g=random.Random(seed); U=[]; ev=[]; h={}; k=n//4
    for i in range(k):
        f,l,x,t=(p+str(i) for p in('fault','link','failing','sensor')); U+=[f,l,x,t]; p=(i-1)//2 if i else None
        h[f]=g.random()<.1; h[l]=g.random()<.5; h[t]=g.random()<.8; h[x]=h[f] or (p is not None and h[l] and h['failing%d'%p])
        ev.append(['iff',x,['or',f,['and',l,'failing%d'%p]] if i else f]); ev.append(['implies',t,lit(x,h[x])]);
        if g.random()<.5: ev.append(lit(t,h[t]))
    order=[]; # depth first, so related unknowns sit together
    st=[0]
    while st:
        i=st.pop(); order+=U[4*i:4*i+4]; st+=[c for c in(2*i+2,2*i+1) if c<k]
    return finish(order,ev,[('C',['failing0']),('C',['fault%d'%(k-1),'failing%d'%(k-1)]),('C',['sensor0','!fault%d'%(k//2)])])
def random_rules(U,h,g): return [('C',[('' if h[u] else '!')+u for u in g.sample(U,3)]) for _ in range(3)]
def clauses(n,density,seed):
    g=random.Random(seed); U=['x%d'%i for i in range(n)]; h={u:g.random()<.5 for u in U}; ev=[]
    while len(ev)<int(density*n):
        c=[(u,g.random()<.5) for u in g.sample(U,3)]
        if any(h[u]==b for u,b in c): ev.append(['or']+[lit(u,b) for u,b in c])
    return finish(U,ev,random_rules(U,h,g))
def weak(n,seed=0): return clauses(n,1.0,seed)
def adversarial(n,seed=0): return clauses(n,2.5,seed)
def parity(n,seed=0):
    g=random.Random(seed); U=['x%d'%i for i in range(n)]; h={u:g.random()<.5 for u in U}; ev=[]
    for _ in range(int(.9*n)):
        c=g.sample(U,3); s=['xor']+c; ev.append(s if h[c[0]]^h[c[1]]^h[c[2]] else ['not',s])
    return finish(U,ev,random_rules(U,h,g))
def otel(n,seed=0):
    """OpenTelemetry demo dependency graph, 3 unknowns per service, 60 per region. Regions share one database."""
    d=yaml.safe_load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'otel-compose.yaml')))['services']
    soft={'otel-collector','telemetry-docs','flagd-ui','load-generator'}; dep={s:[x for x in v.get('depends_on',{}) if x not in soft] for s,v in d.items()}
    topo=[]; 
    def visit(s):
        if s in topo: return
        for x in dep[s]: visit(x)
        topo.append(s)
    for s in dep: visit(s)
    g=random.Random(seed); R=n//(3*len(topo)); U=[]; ev=[]; h={}; name=lambda s,r:'%s.%d'%(s.replace('-','_'),r); down={}
    bad={(r,g.choice(topo)) for r in range(R)}
    for r in range(R):
        for s in topo:
            a=name(s,r); f,x,t='fault:'+a,'degraded:'+a,'telemetry:'+a; U+=[f,x,t]; ds=['degraded:'+name(y,0 if y=='astronomy-db' else r) for y in dep[s]]
            h[f]=(r,s) in bad; h[x]=h[f] or any(h[y] for y in ds); h[t]=g.random()<.8 and not h.get('fault:'+name('otel-collector',r),False)
            ev.append(['iff',x,['or',f]+ds]); ev.append(['implies',t,lit(x,h[x])]); 
            if g.random()<.6: ev.append(lit(t,h[t]))
        ev.append(['implies','fault:'+name('otel-collector',r),['and']+[['not','telemetry:'+name(s,r)] for s in topo]]) if not h['fault:'+name('otel-collector',r)] else None
    top=name('frontend',R-1)
    return finish(U,ev,[('C',['degraded:'+top]),('C',['fault:'+name(topo[0],0),'telemetry:'+top]),('C',['fault:'+top,'!telemetry:'+top])])
F=dict(shared=shared,weak=weak,adversarial=adversarial,parity=parity,otel=otel)
