"""What a verdict cannot give you: exact counts and explanations. Each is compared only with methods that return the same thing.
Budget for each method on each stream: 30 s and 1 GB. A method that stops early reports how far it got.
counts    tree     one shared tree that keeps every unknown, updated in place (from ../adaptive)
          rebuild  compile the records in force again whenever they changed
          ganak    hand the clauses to an exact model counter for each question
breaker   the fewest records whose withdrawal would change a certain answer
          maxsat   ask an optimising solver
          diagram  compile 'still certain' over every combination of records, then take the cheapest path
reason    one minimal set of records that is enough for a certain answer, starting from the proof the careful solver already holds
where     where the careful solver's time goes"""
import sys,os,json,time,subprocess,tempfile,statistics as st,random,logging; logging.disable(30); sys.setrecursionlimit(10**6)
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','adaptive'))
import streams,methods as M; from check import static,sup; from case import V,load; T=time.perf_counter; SECONDS,MB=30,1024
CASES=[('linked',(8,3)),('linked',(16,3)),('grid',1600),('shared',4000),('otel',600),('weak',80),('checks',300),('shifts',200),('adversarial',60)]
def stream(k,z,events=400):
    s=streams.make(k,z,5000,events,dict(fix=50,ask=40,new=10,past=0,add=0,rule=0,close=.8)); w={s['start'][i]['id'] for i in M.Log(s['start']).watch}
    s['events']=[e for e in s['events'] if e[0]!='set' or e[1] not in w]; return s # corrections to evidence only, which all three counters support
def full(s): return load(dict(unknowns=list(s['unknowns']),log=[dict(r,known=0) for r in s['start']]))
def over(t0): return T()-t0>SECONDS or int(next(l for l in open('/proc/self/status') if l.startswith('VmRSS')).split()[1])>MB*1024
def counts(s,how):
    t0=T(); c=full(s); aside=set(); lat=[]; out=[]; from engine import Engine; import ordering
    order=None if how=='ganak' else ordering.improved(c)
    if how=='tree': from inplace import Tree; e=Engine(c,'view',reorder=False,order=order); t=Tree(e,c,order,False)
    if how=='ganak': from ganakengine import Ganak; k=Ganak(c)
    setup=T()-t0; e2=None; print(json.dumps(dict(setup=setup)),flush=True)
    for ev in s['events']:
        a=T()
        if ev[0]=='set':
            aside^={ev[1]}; e2=None
            if how=='tree': t.set(ev[1],ev[2])
            lat.append(T()-a); continue
        q,p=ev[1],sup(ev[2])
        if how=='ganak': r=k.verdict(V(aside=sorted(aside),suppose=p),q); r=(r['worlds'],r['supporting'])
        else:
            if how=='rebuild':
                if e2 is None: e2=Engine(c,'view',reorder=False,order=order)
                e=e2; W,S=e.sets(V(aside=sorted(aside)))
            else: W,S=t.t[1],t.S
            if p is not True: W=W&e.f(p)
            r=(e.n(W),e.n(W&S[q]))
        lat.append(T()-a); out.append([str(x) for x in r]); print(json.dumps(dict(n=len(out),ans=out[-1],ms=lat[-1]*1e3)),flush=True)
        if over(t0): return
    print(json.dumps(dict(done=True,total=T()-t0)),flush=True)
def certain(s,most=25):
    """Certain answers met along the stream, each with the records in force at that moment."""
    m=M.Careful(s['unknowns'],s['start']); seen=set(); out=[]
    for ev in s['events']:
        if ev[0]=='set': m.change(ev); continue
        key=(m.log.version,ev[1],tuple(ev[2]))
        if m.ask(ev[1],ev[2])=='necessary' and key not in seen: seen.add(key); out.append((m.log.version,ev[1],ev[2]))
    g=random.Random(1); return m,sorted(g.sample(out,min(most,len(out))),key=lambda x:x[0])
class Heard: # remembers clauses for the optimiser
    def __init__(s): s.c=[]
    def add_clause(s,c): s.c.append(list(c))
def explain(s,how):
    m,todo=certain(s); t0=T()
    for v,q,p in todo:
        a=T(); on=m.log.then(v)
        if how=='maxsat':
            from pysat.formula import WCNF; from pysat.examples.rc2 import RC2
            h=Heard(); x=M.Solver.__new__(M.Solver); x.log=m.log; x.sw=[]; x.sup={}; x.e=M.Enc(s['unknowns'],'m22'); x.e.sol.delete(); x.e.sol=h; h.c.append([x.e.T]); x.sync(); w=WCNF()
            for c in h.c: w.append(c)
            w.append([-x.sup[q]]); [w.append([l]) for l in x.sup_lits(p)]
            for i,l in enumerate(x.sw):
                if m.log.recs[i]['kind']=='evidence' and on[i]: w.append([l],weight=1)
                else: w.append([l if on[i] else -l])
            with RC2(w) as r: y=r.compute(); size=r.cost if y is not None else None
        elif how=='diagram':
            from engine import Engine; from explain import smallest
            c=static(s,m.log,v); e=Engine(c,'view'); b=e.b; recs=[r for r in c['log']]; b.declare(*['s.'+r['id'] for r in recs if 's.'+r['id'] not in b.vars])
            W,S=e.build(recs,lambda r:b.var('s.'+r['id']) if r['kind']=='evidence' else b.true); N=b.forall(['u.'+u for u in c['unknowns']],~(W&e.f(sup(p)))|S[q]); k,_=smallest(b,N); size=None if k==float('inf') else k
        else: # reason: drop records from the held proof one at a time while it still holds
            ep=m.log.epochs[v]; held=[c for c,e in m.cores.get((q,tuple(p),False),()) if e==ep and all(on[i] for i in c)]
            def fails(keep): keep=set(keep); return not m.e.sol.solve([l if on[i] and (i in keep or m.log.recs[i]['kind']=='rule') else -l for i,l in enumerate(m.sw)]+m.sup_lits(p)+[-m.sup[q]])
            had=bool(held); core=[i for i in (held[0] if held else [i for i,o in enumerate(on) if o]) if m.log.recs[i]['kind']=='evidence']
            if not had: assert fails(core); k=set(m.e.sol.get_core() or ()); core=[i for i in core if m.sw[i] in k]
            first=len(core)
            for i in list(core):
                if fails([x for x in core if x!=i]): core.remove(i)
            assert fails(core); size=[first,len(core)]
        print(json.dumps(dict(size=size,ms=(T()-a)*1e3)),flush=True)
        if over(t0): return
    print(json.dumps(dict(done=True,total=T()-t0,asked=len(todo))),flush=True)
def where(spec):
    s=streams.build(spec); m=M.Careful(s['unknowns'],s['start']); t={'search':0.,'read a world back':0.,'read a proof back':0.}; sol=m.e.sol
    class Timed:
        def __getattr__(z,k): return getattr(sol,k)
        def solve(z,a): x=T(); r=sol.solve(a); t['search']+=T()-x; return r
        def get_model(z): x=T(); r=sol.get_model(); t['read a world back']+=T()-x; return r
        def get_core(z): x=T(); r=sol.get_core(); t['read a proof back']+=T()-x; return r
    m.e.sol=Timed(); old=m.log.then; t['find records in force at an old version']=0.
    def then(v): x=T(); r=old(v); t['find records in force at an old version']+=T()-x; return r
    m.log.then=then; a=T(); n=0
    for e in s['events']:
        if e[0] in('set','add'): m.change(e)
        else: n+=1; m.ask(e[-2],e[-1],e[1] if e[0]=='past' else None)
    tot=T()-a; t['check remembered worlds and proofs, and the rest']=tot-sum(t.values()); return dict(what='where',stream=s['name'],mix=spec[3],total_ms=round(tot*1e3,1),questions=n,answered_without_search=m.free,share={k:round(v/tot,3) for k,v in t.items()})
def go(what,k,z,how):
    f=dict(what=what,stream=f"{k}-{'-'.join(map(str,z)) if isinstance(z,tuple) else z}",how=how)
    p=subprocess.Popen(['timeout','-s','KILL',str(SECONDS+15),sys.executable,__file__,'child',what,json.dumps([k,z]),how],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True); o,e=p.communicate(); rows=[json.loads(l) for l in o.splitlines() if l.endswith('}')]
    a=[r for r in rows if 'ms' in r]; d=next((r for r in rows if r.get('done')),None); l=sorted(r['ms'] for r in a)
    f.update(answered=len(a),finished=bool(d),total_s=round(d['total'],2) if d else None,p50_ms=round(st.median(l),2) if l else None,worst_ms=round(l[-1],1) if l else None); 
    if not d: f['end']='budget' if not e.strip() or 'Memory' in e else e.strip()[-200:]
    return f,[r.get('ans',r.get('size')) for r in a]
if __name__=='__main__':
    if sys.argv[1]=='child': k,z=json.loads(sys.argv[3]); s=stream(k,tuple(z) if isinstance(z,list) else z); (counts if sys.argv[2]=='counts' else explain)(s,sys.argv[4]); sys.stdout.flush(); os._exit(0)
    with open(sys.argv[1],'w') as out:
        for what,hows in(('counts',('tree','rebuild','ganak')),('breaker',('maxsat','diagram')),('reason',('reason',))):
            for k,z in CASES:
                base=[]; 
                for how in hows:
                    f,a=go(what,k,z,how); n=min(len(a),len(base)); assert a[:n]==base[:n],(what,k,z,how,'disagree')
                    if len(a)>len(base): base=a
                    if what!='counts': f['sizes']=a
                    out.write(json.dumps(f)+'\n'); out.flush(); print({x:f[x] for x in f if x!='sizes'},flush=True)
        for spec in streams.held():
            if spec[0] in('shared','linked','checks','shifts') and spec[3] in('mixed','clustered','archive') and spec[4]==3000: out.write(json.dumps(where(spec))+'\n'); out.flush()
