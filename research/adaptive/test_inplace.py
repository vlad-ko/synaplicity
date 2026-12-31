"""Updating in place must give the same verdicts as compiling again, on small cases where withdrawals change many answers."""
import random,sys; import inplace; from inplace import Tree,Engine,V,ordering; from families import F
def run(seeds):
    seen=set(); checks=past=0
    for name,n in(('weak',10),('adversarial',10),('parity',10),('shared',12),('otel',60)):
        for seed in range(seeds):
            c=F[name](n,seed); order=ordering.improved(c); g=random.Random(seed); ev=[r['id'] for r in c['log'] if r['kind']=='evidence']; trees=[]
            for forget in(False,True): e=Engine(c,'view',reorder=False,order=order); trees.append((e,Tree(e,c,order,forget)))
            aside=set(); old=[]
            for step in range(25):
                for x in g.sample(ev,min(len(ev),g.choice((1,1,3)))): aside^={x}; [t.set(x,x not in aside) for _,t in trees]
                f=Engine(c,'view',reorder=False,order=order); W,S=f.sets(V(aside=sorted(aside))); want=tuple(f.word(W,S[q]) for q in sorted(S))
                for e,t in trees: assert t.words()==want,(name,seed,step)
                e,t=trees[0]; assert e.n(t.t[1])==f.n(W); seen|={want}; checks+=2; old.append((want,[t.t[1] for _,t in trees]))
            for want,tops in old:
                for (_,t),W in zip(trees,tops): assert t.words(W)==want; past+=1
    assert len(seen)>=3,seen; print('ok in-place updates',checks,'answers and',past,'past versions match a fresh compile. Verdicts seen:',sorted({x for w in seen for x in w}))
if __name__=='__main__': run(int(sys.argv[1]) if len(sys.argv)>1 else 8)
