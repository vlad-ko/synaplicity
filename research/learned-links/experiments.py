"""python3 experiments.py results/results.json [seed]"""
import itertools,json,math,sys
from fractions import Fraction as F
import numpy as np
from links import *
import answers
SEED=int(sys.argv[2]) if len(sys.argv)>2 else 1; out={}
def put(k,v): out[k]=v; print(k,json.dumps(v),flush=True)
rng=np.random.default_rng(SEED); LINE=math.log(20)
def draw(H,T,p=.08,hidden=0.,rates=None):
    r=np.full(T,p) if rates is None else rates; x=rng.random((H,T))<r; y=rng.random((H,T))<r; c=rng.random((H,T))<hidden; return (x|c).astype(int),(y|c).astype(int)
def rule63(x,y): a=np.cumsum(x,-1); b=np.cumsum(y,-1); c=np.cumsum(x*y,-1); t=np.arange(1,x.shape[-1]+1); return (c>=3)&(c*t>2*a*b)
def test(x,y):
    """The usual chi-square test at 5%, looked at after every episode from the twentieth."""
    a=np.cumsum(x,-1).astype(float); b=np.cumsum(y,-1); c=np.cumsum(x*y,-1); t=np.arange(1,x.shape[-1]+1); d=a*b*(t-a)*(t-b); z=np.where(d>0,t*(c*t-a*b)**2/np.maximum(d,1),0)*(c*t>a*b); z[...,:19]=0; return z>3.84
def ever(x,y,fog=None): return {'direct':float((direct(x,y)>=LINE).any(-1).mean()),'neighbours':float((neighbours(x,y,fog)>=LINE).any(-1).mean()),'rule from #63':float(rule63(x,y).any(-1).mean()),'usual test, looked at every time':float(test(x,y).any(-1).mean())}
N=4000
put('L1 false links, independent sources, 1000 episodes',{f'error rate {p}':ever(*draw(N,1000,p)) for p in(.02,.08,.3)})
def power(h,T,p=.08): x,y=draw(2000,T,p,h); return dict(direct=float((direct(x,y)>=LINE).any(-1).mean()),neighbours=float((neighbours(x,y)>=LINE).any(-1).mean()))
put('L2 links found',{f'hidden cause in {int(100*h)}% of episodes':{T:power(h,T) for T in(50,100,200,500,2000)} for h in(.3,.1,.03)})
T=1000; jump=np.where(np.arange(T)<T//2,.03,.3); slow=.03+.27*np.arange(T)/T; wave=.15+.13*np.sin(np.arange(T)/40)
put('L3 false links when error rates change',{n:ever(*draw(N,T,rates=r)) for n,r in(('a jump',jump),('a slow rise',slow),('waves',wave))})
fdr={}
for bet in(direct,neighbours):
    wrong=[];found=[]
    for _ in range(100):
        m=40; T=400; x=(rng.random((T,m))<.08).astype(int)
        for k in range(10): c=rng.random(T)<.2; x[c,2*k]=1; x[c,2*k+1]=1
        pairs=[(i,j) for i in range(m) for j in range(i)]; A=x[:,[i for i,_ in pairs]].T; B=x[:,[j for _,j in pairs]].T; r=report(bet(A,B)[:,-1]); true={(2*k+1,2*k) for k in range(10)}; hit=sum(pairs[k] in true for k in r); wrong.append((len(r)-hit)/max(1,len(r))); found.append(hit/10)
    fdr[bet.__name__]=dict(false_share=round(float(np.mean(wrong)),4),true_links_found=round(float(np.mean(found)),3))
put('L4 40 sources, 780 possible links, 10 real',fdr)
ends=[]
for _ in range(1000):
    c=(rng.random(1000)<.3)&(np.arange(1000)<600); x=((rng.random(1000)<.08)|c).astype(int); y=((rng.random(1000)<.08)|c).astype(int); ends.append((neighbours(x[:600],y[:600])[-1]>=LINE,neighbours(x[600:],y[600:])[-1]>=LINE,neighbours(x,y)[-1]>=LINE))
put('a link that stops at episode 600',dict(zip(('believed at 600','believed from the last 400 alone','still believed at 1000 if old episodes are never retired'),np.mean(ends,0).round(3).tolist())))
# fresh cases: does knowing who fails together expose a wrong certainty?
def fresh(count,past,foggy):
    rows=[]; changed=0
    for _ in range(count):
        n=int(rng.integers(3,7)); mine=rng.random()<.6; share=(rng.random(n)<.6)&mine; names=[f's{i}' for i in range(n)]
        def episode(size):
            t=rng.random(size)<.5; fog=(rng.random(size)<.2) if foggy else np.zeros(size,bool); c=rng.random(size)<.3; p=np.where(fog,.35,.08)[:,None]; fail=(rng.random((size,n))<p)|(c[:,None]&share&~t[:,None]); return t,fail.astype(int),fog
        _,err,fog=episode(past); reg=Registry(names).learn(err); t,f,_=episode(1); shows=[bool(t[0])!=bool(b) for b in f[0]]; seen=dict(zip(names,shows)); a=answers.ask(seen,reg); b=answers.ask(seen,Registry(names)); changed+=a['established']!=b['established']
        if a['established']=='must': rows.append((bool(t[0]),sum(shows),len(reg.groups([x for x in names if seen[x]])),a.get('if_all_true','must')!='must'))
    def auc(k): R=[r[k] for r in rows if r[0]]; W=[r[k] for r in rows if not r[0]]; return round(sum((a<b)+.5*(a==b) for a in W for b in R)/(len(W)*len(R)),3)
    W=[r for r in rows if not r[0]]; R=[r for r in rows if r[0]]; return dict(certain=len(rows),wrong=len(W),score_counting_sources=auc(1),score_with_learned_links=auc(2),wrong_ones_flagged=round(np.mean([r[3] for r in W]),3),right_ones_flagged=round(np.mean([r[3] for r in R]),3),established_answers_changed=changed)
put('L5 and L6 fresh cases',{'50 past episodes':fresh(4000,50,False),'150 past episodes':fresh(4000,150,False),'150, with hard nights':fresh(4000,150,True)})
# hard nights
T=400; H=4000; fog=rng.random((H,T))<.2; p=np.where(fog,.4,.05); x=(rng.random((H,T))<p).astype(int); y=(rng.random((H,T))<p).astype(int)
c=rng.random((H,T))<.1; real=float((neighbours((x|c).astype(int),(y|c).astype(int),fog)>=LINE).any(-1).mean()) # and a real link is still found
put('hard nights, nothing shared',dict(nobody_records_fog=ever(x,y),fog_recorded=dict(neighbours=float((neighbours(x,y,fog)>=LINE).any(-1).mean()),real_link_found=real)))
# direction: three different worlds, one picture
r,k=F(1,10),F(4,5) # A is wrong 1 time in 10. The other repeats it 4 times in 5 and otherwise fails on its own at the same rate
def table(f):
    d={}
    for v,w in f: d[v]=d.get(v,0)+w
    return {str(a):str(b) for a,b in sorted(d.items())}
coin=[(1,r),(0,1-r)]; AB=table([((a,b if not s else a),pa*pb*ps) for a,pa in coin for b,pb in coin for s,ps in((1,k),(0,1-k))]); BA=table([((a if not s else b,b),pa*pb*ps) for a,pa in coin for b,pb in coin for s,ps in((1,k),(0,1-k))]); CC=table([((c,c) if s else (a,b),pc*pa*pb*ps) for c,pc in coin for a,pa in coin for b,pb in coin for s,ps in((1,k),(0,1-k))])
do=lambda w:{'A feeds B':str(k+(1-k)*r),'B feeds A':str(r),'both read C':str(r)}[w]; do2=lambda w:{'A feeds B':str(r),'B feeds A':str(k+(1-k)*r),'both read C':str(r)}[w]
assert AB==BA==CC; put('direction',dict(what_all_three_look_like=AB,chance_B_is_wrong_if_we_make_A_wrong={w:do(w) for w in('A feeds B','B feeds A','both read C')},chance_A_is_wrong_if_we_make_B_wrong={w:do2(w) for w in('A feeds B','B feeds A','both read C')}))
json.dump(out,open(sys.argv[1],'w'),indent=1)
