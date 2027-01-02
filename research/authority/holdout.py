"""Second distribution-matched sample. See SECOND.md."""
from adapt import adaptive
from route import eligible
from collections import Counter
import contextlib,random,io
with contextlib.redirect_stdout(io.StringIO()):
    from test import verify,directory

freeze='bde2d3f27385b79582dc18b25c2fae19d977eaac'
pools=[Counter(),Counter()]
for seed in [int(freeze[i:i+8],16) for i in (0,8,16)]:
    rng=random.Random(seed)
    counts=Counter()
    for trial in range(100):
        def column():
            return ''.join(rng.choice('01') for _ in range(8))
        a,b=column(),column()
        while len(set(zip(a,b)))<4:
            a,b=column(),column()
        target=''.join(str(int(x!=y)) for x,y in zip(a,b))
        cols=[a,a,b,b]+[column() for _ in range(4)]
        rows=[[str(i),'q'+str(i),col,rng.randint(1,5),str(i//2 if trial%2 else i),
               rng.choice(['ok']*12+['hidden','absent','no-grant','revoked','wrong-claim','wrong-subject','stale'])]
              for i,col in enumerate(cols)]
        x,y,stats=verify(target,rows)

        offers=eligible(*directory(rows))
        for loss,bound in enumerate((x,y)):
            r=adaptive(target,offers,bool(loss))
            assert (r is None)==(bound is None)
            if r is None:
                continue
            best,forced,provider=r
            pools[loss].update(plans=1,cheaper=int(best<bound),first_miss=int(best<forced),
                               fixed=bound,optimal=best,forced=forced)
for loss,pool in enumerate(pools):
    print(loss,dict(pool))
