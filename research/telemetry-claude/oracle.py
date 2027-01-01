"""Independent answers. Recomputes every reading from the formulas in #53, applies corrections to single readings, and evaluates both claims.
Shares no code with the JavaScript or Rust. Nothing is summarised first.   python3 oracle.py SERVICES mixed|plain"""
import sys,json,hashlib,collections
import numpy as np
N=int(sys.argv[1]); mixed=sys.argv[2]=='mixed'
fixes=dict(one=(0,1,4,5,None,'all'),ten=(0,10,4,5,None,'all'),hundred=(0,100,4,5,None,'all'),tenant=(0,100,4,5,0,'all'),overlap=(5,20,5,6,None,'all'),tenSeen=(0,10,4,5,None,'seen'))
cases={'builds under 1':(['one'],0),'builds under 10':(['ten'],0),'builds under 100':(['hundred'],0),'tenant 0 only':(['tenant'],0),'restored':([],0),'overlapping':(['ten','overlap'],0),'overlap, first restored':(['overlap'],0),'late readings, covered':(['ten'],1),'late readings, kept':(['tenSeen'],1),'as known before the correction':([],0)}
i=np.arange(1000); before={k:np.zeros(N,np.uint16) for k in cases}; after={k:np.zeros(N,np.uint16) for k in cases}; read=0
for s in range(N):
    t,m=s//100,s%100; probe=1024 if (t+m)%4==0 else 0
    for k in cases: before[k][s]|=probe; after[k][s]|=probe
    build=np.where(i>=400,(m+1)%100,m) if mixed else np.full(1000,m)
    for b in range(10):
        slow=(37*i+s)%100<(20 if (t+m+b)%5==0 else 2)
        if mixed: slow=slow&~((i>=400)&(build%2==0))
        ms=np.where(slow,800+i%200,50+i%70); read+=1000
        for k,(names,late) in cases.items():
            L=late and m==3 and b==4; B=np.concatenate([build,np.full(1000,3)]) if L else build; D=np.concatenate([ms,np.where(np.arange(1000)%2==0,900,60)]) if L else ms; arrived=np.arange(len(D))>=1000
            keep=np.ones(len(D),bool)
            for f in names:
                lo,hi,b0,b1,ten,reach=fixes[f]
                if b0<=b<=b1 and ten in(None,t): keep&=~((B>=lo)&(B<hi)&(~arrived if reach=='seen' else True))
            if (D>=500).sum()*10>=len(D): before[k][s]|=1<<b
            x=D[keep]
            if len(x) and (x>=500).sum()*10>=len(x): after[k][s]|=1<<b
def kind(x,y): return 'unchanged' if x==y else 'lost' if not y else 'gained' if not x else 'fewer routes' if x&y==y else 'more routes' if x&y==x else 'replaced'
W=(0b10000111111,0b11111110000); out={}
for k in cases:
    t=collections.Counter(kind(int(x)&w,int(y)&w) for x,y in zip(before[k],after[k]) for w in W)
    out[k]=dict(sha=hashlib.sha256(before[k].astype('<u2').tobytes()+after[k].astype('<u2').tobytes()).hexdigest()[:16],tally=dict(t),supported_before=sum(bool(int(x)&w) for x in before[k] for w in W),supported_after=sum(bool(int(x)&w) for x in after[k] for w in W),other_tenants_changed=int((before[k][100:]!=after[k][100:]).sum()))
print(json.dumps(dict(services=N,mixed=mixed,readings=read,cases=out),indent=1))
