"""Every method against an exhaustive checker that shares no evaluation code with them, on cases small enough to try every world."""
import sys,collections
import streams,methods as M; from oracle import verdict as oracle; from case import load,V
def static(s,log,v):
    """The case as it stood at version v, for a checker that knows nothing about streams."""
    on=log.then(v); recs=[dict(r,known=0) for r,o in zip(log.recs,on) if o]; ids={r['id'] for r in recs}
    recs=[r for r in recs if r['kind']=='evidence' or all(x[0]!='@' or x[1:] in ids for x in r['when'])] # a rule that leans on an absent record cannot fire
    return load(dict(unknowns=list(s['unknowns']),log=[dict(r) for r in recs]))
def sup(q): return ['and']+[['not',x[1:]] if x[0]=='!' else x for x in q] if q else True
def run(seeds,events=120):
    n=past=0; words=collections.Counter()
    for kind,size in(('weak',7),('parity',8),('shared',8),('adversarial',6),('checks',9),('shifts',8),('grid',8)):
        for seed in range(seeds):
            s=streams.make(kind,size,seed,events,dict(new=8,add=8,rule=5,past=20,fix=40,ask=30,close=.5*(seed%2))); ms={k:c(s['unknowns'],s['start']) for k,c in M.METHODS.items()}
            M.Selector.PAY,M.Selector.WINDOW=(0,20) if seed%2 else (1,200); known={} # half the seeds force the selector to switch often
            for e in s['events']:
                if e[0] in('set','add'): [m.change(e) for m in ms.values()]; continue
                log=ms['solver'].log; v=e[1] if e[0]=='past' else log.version; key=(v,e[-2],tuple(e[-1]))
                if key not in known: c=static(s,log,v); known[key]=oracle(c,V(suppose=sup(e[-1])),e[-2])['verdict'] if e[-2] in c['conclusions'] else M.word(False,oracle(load(dict(unknowns=c['unknowns'],log=[dict(r) for r in c['log']]+[dict(id='zz',kind='rule',known=0,when=[c['unknowns'][0]],**{'for':'ZZ'})])),V(suppose=sup(e[-1])),'ZZ')['worlds']>0)
                for k,m in ms.items(): a=m.ask(e[-2],e[-1],e[1] if e[0]=='past' else None); assert a==known[key],(s['name'],k,e,a,known[key])
                n+=4; past+=4*(e[0]=='past'); words[known[key]]+=1
    M.Selector.PAY,M.Selector.WINDOW=1.0,200; print('ok',n,'answers,',past,'of them about earlier versions, match an exhaustive check.',dict(words))
M_support=M.Summary.support
def breakers(seeds):
    """The optimiser's smallest breakers against trying every combination of up to three records."""
    import other,io,json,contextlib,itertools
    n=collections.Counter()
    for kind,z in(('weak',8),('parity',8),('shared',8),('checks',9),('shifts',8),('grid',8)):
        for seed in range(seeds):
            s=streams.make(kind,z,seed,150,dict(new=10,past=0,add=0,rule=0,close=.5)); m,todo=other.certain(s); f=io.StringIO()
            with contextlib.redirect_stdout(f): other.explain(s,'maxsat')
            got=[json.loads(l)['size'] for l in f.getvalue().splitlines() if '"ms"' in l]; assert len(got)==len(todo)
            for (v,q,p),k in list(zip(todo,got))[:6]:
                c=static(s,m.log,v); ev=[r['id'] for r in c['log'] if r['kind']=='evidence']
                best=next((j for j in range(4) if any(oracle(c,V(aside=x,suppose=sup(p)),q)['verdict']!='necessary' for x in itertools.combinations(ev,j))),None)
                assert best==k or best is None and (k is None or k>3),(s['name'],q,p,best,k); n[k]+=1
    print('ok smallest breakers match trying every combination, by size:',dict(n))
if __name__=='__main__':
    breakers(6)
    run(int(sys.argv[1]) if len(sys.argv)>1 else 4)
    def broken(cls,name,new,what):
        old=getattr(cls,name); setattr(cls,name,new)
        try: run(6)
        except AssertionError: print('ok caught:',what)
        else: raise SystemExit('missed: '+what)
        finally: setattr(cls,name,old)
    broken(M.Careful,'proof',lambda s,key,on,ep:key in s.cores,'an old proof reused after one of its records was withdrawn')
    broken(M.Careful,'fits',lambda s,p:True,'a remembered world reused after new evidence ruled it out')
    place=M.Summary.place; broken(M.Summary,'place',lambda s,i,on:place(s,i,True),'a summary that ignores withdrawals')
