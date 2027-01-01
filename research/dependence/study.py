"""Offline dependence study. Run python3 study.py > runs.json."""
import json
import platform
from itertools import combinations, product
from math import comb
import numpy as np

PAIRS = list(combinations(range(8), 2))
LINKS = {(0, 1), (2, 3)}
OTHER = {(0, 2), (1, 3)}
CONDITIONS = ['stable', 'null', 'hidden', 'shift']
# Log factorials for the largest block.
LF = np.r_[0., np.cumsum(np.log(np.arange(1, 401)))]


def overlap(n, a, b):
    """Probability of k common positives after random pairing within a stratum."""
    k = np.arange(max(0, a+b-n), min(a, b)+1)
    logp = -LF[k]-LF[a-k]-LF[b-k]-LF[n-a-b+k]
    p = np.exp(logp-logp.max())
    return np.pad(p/p.sum(), (int(k[0]), 0))


def detect(x, context):
    observed = x.T @ x
    strata = [x[context == c] for c in np.unique(context)]
    margins = [(len(z), z.sum(axis=0)) for z in strata]
    tails = {}
    for i,j in PAIRS:
        p = np.ones(1)
        for n, counts in margins:
            p = np.convolve(p, overlap(n,counts[i],counts[j]))
        tails[i,j] = float(p[observed[i,j]:].sum())
    selected = set()
    for rank, pair in enumerate(sorted(tails,key=tails.get)):
        if tails[pair] > .05/(len(PAIRS)-rank):
            break
        selected.add(pair)
    return selected


def block(domain, condition, seed, t):
    rng = np.random.default_rng([seed, t, domain, 6401])
    context = rng.integers(2,size=400)
    # Conditional rates are the same across sources, different across contexts.
    rates = ((.03,.38),(.12,.65))[domain]
    p = np.array(rates)[context]
    x = (rng.random((400,8)) < p[:,None]).astype(int)
    surprise = np.zeros(len(x),dtype=bool)
    if condition == 'hidden':
        # A shared environment for four unrelated sources, invisible to the test.
        surprise = rng.random(400) < .25
        x[surprise,:4] = (rng.random((surprise.sum(),4)) < .94)
    if condition in ('stable','shift'):
        for i,j in sorted(OTHER if condition=='shift' and t else LINKS):
            mask = rng.random(400) < (.55,.28)[domain]
            x[mask,j] = x[mask,i]
    return x,context,surprise


def check():
    # Direct enumeration of small fixed-margin tables.
    for n in range(1,10):
        for a,b in product(range(n+1),repeat=2):
            dist = np.zeros(min(a,b)+1)
            for pos in combinations(range(n),b):
                dist[sum(i<a for i in pos)] += 1
            np.testing.assert_allclose(overlap(n,a,b),dist/comb(n,b))
    # Identical observations from direct copying and a shared upstream cause.
    # A fair binary signal with 20% copying, otherwise independent.
    # Alternative: a fair latent bit, each reader flips independently at rate e.
    e = (1-np.sqrt(.2))/2
    for a,b in product([0,1],repeat=2):
        copy = .5*(.2*(a==b)+.8*.5)
        shared = sum(.5*(e if a!=u else 1-e)*(e if b!=u else 1-e) for u in [0,1])
        assert abs(copy-shared)<1e-12


def run():
    check()
    runs=[]
    for d,condition,seed in product(range(2),CONDITIONS,range(100)):
        blocks=[block(d,condition,seed,t) for t in range(2)]
        for method in ['pooled','adjusted']:
            sets=[detect(x,c if method=='adjusted' else np.zeros_like(c)) for x,c,_ in blocks]
            runs.append([d,condition,seed,method,*[sorted(s) for s in sets]])
    print(json.dumps(dict(python=platform.python_version(),numpy=np.__version__,runs=runs)))


if __name__=='__main__':
    run()
