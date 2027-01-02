"""Learned links between sources. A link is a hypothesis with its own identity, version and reasons. It is never evidence.

err[t][i] is 1 when source i turned out wrong in episode t. That needs the truth to have arrived."""
import hashlib,json,math
import numpy as np
def xlogx(a,n): return np.where(a>0,a*np.log(np.maximum(a,1)/np.maximum(n,1)),0.0)
def direct(x,y):
    """Bets on any steady joint pattern against the best independent explanation. Returns log wealth after every episode. Assumes steady error rates."""
    cells=np.stack([(1-x)*(1-y),(1-x)*y,x*(1-y),x*y],-1).astype(float); n=np.cumsum(cells,-2); T=np.arange(1,x.shape[-1]+1); past=n-cells
    bet=np.cumsum(np.log((cells*(past+.5)).sum(-1)/(T+1)),-1); a=n[...,2]+n[...,3]; b=n[...,1]+n[...,3]
    best=xlogx(a,T)+xlogx(T-a,T)+xlogx(b,T)+xlogx(T-b,T); return bet-best
ODDS=(.6,.7,.8,.9,.97)
def neighbours(x,y,fog=None):
    """Two episodes at a time. If each source failed exactly once, was it the same night? For unconnected sources that is a fair coin, even if error rates drift slowly."""
    T=x.shape[-1]//2*2; a,b=x[...,0:T:2],x[...,1:T:2]; c,d=y[...,0:T:2],y[...,1:T:2]; use=(a!=b)&(c!=d)
    if fog is not None: use=use&(fog[...,0:T:2]==fog[...,1:T:2])
    same=np.cumsum(use&(a==c),-1); other=np.cumsum(use&(a!=c),-1); w=np.stack([same*math.log(2*q)+other*math.log(2*(1-q)) for q in ODDS],-1); m=w.max(-1); e=m+np.log(np.exp(w-m[...,None]).mean(-1))
    return np.repeat(e,2,-1)
def report(logs,level=.05):
    """Which of many links to report, so that on average at most this share of reported links is false (e-BH). Works however the links are related."""
    K=len(logs); order=np.argsort(-logs); k=0
    for i,j in enumerate(order,1):
        if logs[j]>=math.log(K/(i*level)): k=i
    return sorted(int(j) for j in order[:k])
class Registry:
    """Hypotheses, each with what it rests on. Nothing here can write to a model or to evidence."""
    def __init__(s,names): s.names=list(names); s.version=0; s.links={}
    def learn(s,err,fog=None,level=.05,bet=neighbours):
        err=np.asarray(err); m=err.shape[1]; pairs=[(i,j) for i in range(m) for j in range(i)]
        if not pairs or len(err)<2: return s
        logs=np.array([(bet(err[:,i],err[:,j],fog) if bet is neighbours else bet(err[:,i],err[:,j]))[-1] for i,j in pairs]); s.version+=1; s.links={}
        for k in report(logs,level):
            i,j=pairs[k]; who=sorted((s.names[i],s.names[j])); body=dict(kind='hypothesis',says='these sources fail together more often than chance',sources=who,version=s.version,episodes=len(err),e_value=round(float(math.exp(min(logs[k],700))),1),does_not_say=['which one feeds the other','whether they share a source or only share hard conditions']); s.links['+'.join(who)]={**body,'id':hashlib.sha256(json.dumps([who,s.version,len(err)]).encode()).hexdigest()[:12]}
        return s
    def groups(s,among):
        g={x:x for x in among}
        def top(x):
            while g[x]!=x: x=g[x]
            return x
        for l in s.links.values():
            a,b=l['sources']
            if a in g and b in g: g[top(a)]=top(b)
        out={}
        for x in among: out.setdefault(top(x),[]).append(x)
        return list(out.values())
