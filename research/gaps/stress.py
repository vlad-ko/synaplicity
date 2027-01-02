"""Post hoc controls, outside the frozen study."""
from gaps import table
import subprocess,sys,time

def duplicates(n):
    # One negative row. Positive row i differs only in columns 2i and 2i+1.
    # Every solution needs one column from each pair, hence known minimum n.
    rows=[(0,[0]*(2*n))]+[(1,[int(j//2==i) for j in range(2*n)]) for i in range(n)]
    start=time.monotonic()
    r=table(rows,[1]*(2*n),2*n)
    assert r['cost']==n
    print(n,'duplicate pairs, cost',n,'seconds',round(time.monotonic()-start,5))
if len(sys.argv)>1:
    duplicates(int(sys.argv[1]))
else:
    for n in [8,12,16,20,24]:
        try:
            subprocess.run([sys.executable,__file__,str(n)],timeout=5,check=True)
        except subprocess.TimeoutExpired:
            print(n,'duplicate pairs, incomplete (5s)',flush=True)
            break
    # A second check of an old display adds nothing. A trusted origin comparison
    # separates two indistinguishable histories. Access to only one origin does not.
    from itertools import product
    for k in range(3):
        rows=[(x!=y,[a,b,a]+[x,y][:k]) for x,y,a,b in product([0,1],repeat=4) if x!=y or a==b]
        r=table(rows,[1]*(3+k),3)
        print(k,'origin ids',r)
        assert r['status']==('extend' if k==2 else 'blind')
