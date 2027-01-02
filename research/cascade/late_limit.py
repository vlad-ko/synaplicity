"""N1. How many numbers must be tried for a late limit? python3 late_limit.py 300 [first seed]"""
import collections,importlib.util,json,os,random,sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../scope',here+'/../relations',here+'/../planner']
from local import Net,norm,answer,split,parts
sp=importlib.util.spec_from_file_location('rc',here+'/../relations/check.py'); rc=importlib.util.module_from_spec(sp); sp.loader.exec_module(rc)
def bound(R,q):
    """Every number in play, added up, plus one. A loop can't use more than that."""
    return sum(abs(t[-1])+1 for (H,N,U) in R for t in(*H,*N) if not isinstance(t,str))+sum(abs(t[2])+1 for t in q if not isinstance(t,str))+1
def main(count,start):
    T=collections.Counter(); used=[]
    for seed in range(start,start+count):
        r=random.Random(seed); rules=rc.case(r,r.random()<.7)[:7]; R=[(x,w) for H,N,U,w in rules for x in norm((H,N,U))]; q=rc.rel(r); Q=split(q)[0]; names=sorted({z for (H,N,U),_ in R for t in(*H,*N) for z in parts(t)}|{z for t in Q for z in parts(t)})
        if not names: continue
        x=r.choice(names); y=r.choice([n for n in names if n!=x]+['0']); B=bound([a for a,_ in R],Q); far=B*8
        def at(c): return answer(Net([a for a,_ in R]+[(((x,y,c),),(),())],[w for _,w in R]+['late']),q)[0]
        got={c:at(c) for c in {*range(-B,B+1),*[s*k for s in(1,-1) for k in(B+1,B+2,2*B,3*B+1,5*B,far)]}}; all_=set(got.values()); near={v for c,v in got.items() if abs(c)<=B}; quarter={v for c,v in got.items() if abs(c)<=B//4}
        T['cases']+=1; T['the bound missed an answer']+=near!=all_; T['a quarter of it missed one']+=quarter!=all_; T['the late limit matters']+=len(all_)>1; used.append(B)
        s=sorted(got); lo=[c for c in s if c<-B]; hi=[c for c in s if c>B]; T['not constant beyond the bound']+=len({got[c] for c in lo})>1 or len({got[c] for c in hi})>1
    used.sort(); return dict(T,median_bound=used[len(used)//2],largest_bound=used[-1])
if __name__=='__main__':
    a=main(int(sys.argv[1]),int(sys.argv[2]) if sys.argv[2:] else 0); print(json.dumps(a)); sys.exit(bool(a['the bound missed an answer']))
