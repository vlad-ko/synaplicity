"""Z5 and Z6. Raw events reduced to summaries. python3 history.py results/history.json"""
import json,math,sys,time
import numpy as np
sys.path[1:1]=[sys.path[0]+'/../learned-links']
out={}
def put(k,v): out[k]=v; print(k,json.dumps(v),flush=True)
# Direct (from learned links) needs four totals per pair, in time order only for its running bet. The batch form below depends on totals alone.
from math import lgamma
def strength(c11,a,b,n):
    """Log of how much a fair gambler would have won, from four counts. Order of events does not matter."""
    c=np.array([n-a-b+c11,b-c11,a-c11,c11],float); lg=np.vectorize(lgamma); bet=lg(c+.5).sum(0)-4*lgamma(.5)+lgamma(2)-lg(np.asarray(n)+2.)
    f=lambda k:np.where(k>0,k*np.log(np.maximum(k,1e-300)/n),0.)
    return bet-(f(a*1.)+f(n-a*1.)+f(b*1.)+f(n-b*1.))
def same_as_stream():
    from links import direct
    r=np.random.default_rng(3); worst=0
    for _ in range(200): x=(r.random(300)<.1).astype(int); y=((r.random(300)<.1)|(x&(r.random(300)<.3))).astype(int); worst=max(worst,abs(float(direct(x,y)[-1])-float(strength((x*y).sum(),x.sum(),y.sum(),300))))
    return worst
put('summary gives the same strength as the running bet, largest difference',same_as_stream())
S=64; total=0; summary=np.zeros((S,S),np.int64); ones=np.zeros(S,np.int64); N=0; rng=np.random.default_rng(7); t_make=t_sum=0.; B=2_000_000; blocks=160 # every row is one moment at which 64 sources were each right or wrong
rows=None
for k in range(blocks):
    t=time.perf_counter(); w=rng.integers(0,1<<63,(3,B),dtype=np.uint64)*np.uint64(2)+rng.integers(0,2,(3,B),dtype=np.uint64); bits=w[0]&w[1]&w[2] # each wrong one time in eight
    c=rng.integers(0,1<<63,B,dtype=np.uint64); c=(c&np.uint64(1))&((c>>np.uint64(1))&np.uint64(1))&((c>>np.uint64(2))&np.uint64(1))&((c>>np.uint64(3))&np.uint64(1)); bits=bits|(c<<np.uint64(5))|(c<<np.uint64(9)); t_make+=time.perf_counter()-t
    t=time.perf_counter(); packed=np.unpackbits(bits.view(np.uint8).reshape(B,8),axis=1,bitorder='little').astype(np.float32); g=(packed.T@packed).astype(np.int64); summary+=g; ones+=np.diag(g); N+=B; t_sum+=time.perf_counter()-t
    if k==0: first=(g,np.diag(g).copy(),packed[:].astype(np.int64))
put('events reduced',dict(events=N*S,seconds=round(t_sum,2),events_per_second=round(N*S/t_sum),summary_bytes=int(summary.nbytes),threads='numpy default, 2 cores'))
g,d,p=first; slow=sum(p[i:i+100000].T@p[i:i+100000] for i in range(0,B,100000)); put('exact against plain integer counting',bool((slow==g).all()))
t=time.perf_counter(); E=strength(summary,ones[:,None],ones[None,:],N); i,j=np.tril_indices(S,-1); K=len(i); e=E[i,j]; o=np.argsort(-e); k=max([r for r in range(1,K+1) if e[o[r-1]]>=math.log(K/(r*.05))] or [0]); put('links found from the summary',dict(pairs=K,found=[[int(j[x]),int(i[x])] for x in o[:k]],planted=[[5,9]],milliseconds=round(1000*(time.perf_counter()-t),1)))
# correcting history: a faulty block is withdrawn
t=time.perf_counter(); less=summary-g; dt=time.perf_counter()-t; redo=True; put('withdraw 2 million moments by subtraction',dict(microseconds=round(1e6*dt,1),note='possible for totals. A running maximum, a first time or a latest value cannot be undone this way'))
m=np.maximum.reduce([10,40,25]); put('a maximum cannot be undone',dict(readings=[10,40,25],summary=int(m),after_withdrawing_40='unknown from the summary alone. The answer is 25'))
# Z6: how much history do many sources need?
def needed(sources,hidden=.1,p=.08,real=1,tries=60):
    K=sources*(sources-1)//2; line=math.log(K/(real*.05)); r=np.random.default_rng(1); T=np.unique(np.geomspace(20,20000,120).astype(int)); got=[]
    q1=p+(1-p)*hidden; q11=hidden+(1-hidden)*p*p; cells=[1-2*q1+q11,q1-q11,q1-q11,q11]
    for _ in range(tries):
        z=np.cumsum(r.multinomial(1,cells,size=20000),0)[T-1]; s=strength(z[:,3],z[:,2]+z[:,3],z[:,1]+z[:,3],T); hit=np.nonzero(s>=line)[0]; got.append(int(T[hit[0]]) if len(hit) else 20001)
    return dict(pairs=K,median_episodes_to_report_one_real_link=int(np.median(got)))
put('history needed as sources grow',{str(n):needed(n) for n in(2,40,1000,5000,100000)})
n=5000; T=20000; x=(rng.random((T,n))<.08); c=rng.random(T)<.1
for a in range(0,40,2): c=rng.random(T)<.1; x[:,a]|=c; x[:,a+1]|=c
t=time.perf_counter(); f=x.astype(np.float32); G=np.zeros((n,n),np.float32)
for b in range(0,T,2500): G+=f[b:b+2500].T@f[b:b+2500]
one=np.diag(G).astype(float); count=time.perf_counter()-t; t=time.perf_counter(); K=n*(n-1)//2; cand=[]
ex=one[:,None]*one[None,:]/T; ii,jj=np.nonzero(np.tril(G>ex+4*np.sqrt(ex),-1)); e=strength(G[ii,jj].astype(float),one[ii],one[jj],T); o=np.argsort(-e); k=max([r for r in range(1,len(e)+1) if e[o[r-1]]>=math.log(K/(r*.05))] or [0]); found={(int(jj[q]),int(ii[q])) for q in o[:k]}; want={(a,a+1) for a in range(0,40,2)}
put('5,000 sources',dict(pairs=K,episodes=T,readings=n*T,counting_seconds=round(count,1),search_seconds=round(time.perf_counter()-t,2),real_links_found=f'{len(found&want)} of 20',false_links=len(found-want),table_mib=round(n*n*4/2**20)))
json.dump(out,open(sys.argv[1],'w'),indent=1)
