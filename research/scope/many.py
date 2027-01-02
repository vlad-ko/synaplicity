import sys,json,collections; sys.path.insert(0,'.')
from concurrent.futures import ProcessPoolExecutor as P
import check
def j(a): return getattr(check,a[0])(a[1],a[2])
def go(f,n,z,k=10):
    T=collections.Counter(); W=collections.Counter()
    with P(2) as p:
        for x in p.map(j,[(f,n//k,z+i*(n//k)) for i in range(k)]):
            if isinstance(x,tuple): T.update(x[0]); W.update(x[1])
            else: T.update(x)
    print(f,json.dumps(T),json.dumps(dict(sorted(W.items()))) if W else '',flush=True)
if __name__=='__main__':
    for f,n in zip(sys.argv[2::2],sys.argv[3::2]): go(f,int(n),int(sys.argv[1]))
