"""The selector against trying every assignment, on small random histories with audiences and revisions. python3 small.py"""
import random,sys
from select_evidence import Memory,Selector
def brute(rows,revs,day,who,target,n):
    on={r[0]:1 for r in rows}
    for i,k,a in sorted(revs,key=lambda r:r[1]):
        if k<=day: on[i]=a
    vis=[(a,b) for i,_,k,w,a,b in rows if k<=day and w in(0,who) and on[i]]; s={w>>(target-1)&1 for w in range(1<<n) if all(a and not w>>(a-1)&1 or b and w>>(b-1)&1 for a,b in vis)}; return 'conflict' if not s else 'open' if len(s)==2 else 'must' if 1 in s else 'ruled out'
r=random.Random(21); n=bad=0
for _ in range(1500):
    k=6; rows=[]
    for i in range(r.randint(3,12)): x,y=r.sample(range(1,k+1),2); rows.append((i,0,r.randint(0,9),r.choice([0,0,1,2]),*r.choice([(0,x),(x,0),(x,y),(x,y),(x,y)])))
    revs=[(i,d,a) for i in r.sample(range(len(rows)),2) for a,d in enumerate(sorted(r.sample(range(10),2)))]; S=Selector(Memory(rows,revs))
    for _ in range(8): d,w,t=r.randint(0,9),r.choice([1,2]),r.randint(1,k); n+=1; bad+=S.ask(0,d,w,t)[0]!=brute(rows,revs,d,w,t,k)
print(n,'questions,',bad,'wrong'); sys.exit(bool(bad))
