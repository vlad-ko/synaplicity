"""Complete scans. Every visible record of the tenant is examined for every question."""
import sqlite3
import numpy as np
class Arrays:
    """Fast array code. Loads everything once."""
    def __init__(s,path):
        d=sqlite3.connect(f'file:{path}?mode=ro',uri=True); R=np.array(d.execute('SELECT id,tenant,known,audience,a,b FROM events').fetchall(),dtype=np.int64); s.t={}; s.pos={}
        for t in np.unique(R[:,1]): s.t[int(t)]=R[R[:,1]==t]
        s.revs=d.execute('SELECT r.id,e.tenant,r.known,r.active FROM revisions r JOIN events e ON e.id=r.id ORDER BY r.known,r.rowid').fetchall(); s.n={t:int(r[:,4:].max())+1 for t,r in s.t.items()}
    def ask(s,tenant,day,who,target):
        R=s.t[tenant]; keep=(R[:,2]<=day)&((R[:,3]==0)|(R[:,3]==who))
        for i,t,k,on in s.revs:
            if t==tenant and k<=day: j=np.searchsorted(R[:,0],i); keep[j]=bool(on) and R[j,2]<=day and R[j,3] in(0,who)
        a=R[keep,4]; b=R[keep,5]
        true=spread_from(a,b,s.n[tenant])
        if true is None: return 'conflict',len(a)
        if true[target]: return 'must',len(a)
        x=forward(a,b,s.n[tenant],target); return ('ruled out' if x else 'open'),len(a)
def spread_from(a,b,n):
    on=np.zeros(n,bool); on[b[(a==0)]]=True; r=a>0; x,y=a[r],b[r]; c=-1
    while True:
        m=int(on.sum())
        if m==c: return None if on[0] else on
        c=m; on[y[on[x]]]=True
        if on[0]: return None
def forward(a,b,n,target):
    on=np.zeros(n,bool); on[target]=True; r=a>0; x,y=a[r],b[r]; c=-1
    while True:
        m=int(on.sum())
        if on[0]: return True
        if m==c: return False
        c=m; on[y[on[x]]]=True
class Plain:
    """Plain Python, grouped by tenant, no packages."""
    def __init__(s,path):
        d=sqlite3.connect(f'file:{path}?mode=ro',uri=True); s.t={}; s.revs={}
        for i,t,k,w,a,b in d.execute('SELECT id,tenant,known,audience,a,b FROM events'): s.t.setdefault(t,[]).append((i,k,w,a,b))
        for i,k,on in d.execute('SELECT id,known,active FROM revisions ORDER BY known,rowid'): s.revs.setdefault(i,[]).append((k,on))
    def ask(s,tenant,day,who,target):
        off={i for i,h in s.revs.items() if [1]+[on for k,on in h if k<=day] and ([1]+[on for k,on in h if k<=day])[-1]==0}; g={}; n=0
        for i,k,w,a,b in s.t[tenant]:
            if k<=day and (w==0 or w==who) and i not in off: n+=1; g.setdefault(a,[]).append(b)
        def go(start):
            seen=set(start); todo=list(start)
            while todo:
                for y in g.get(todo.pop(),()):
                    if y not in seen:
                        if y==0: return None
                        seen.add(y); todo.append(y)
            return seen
        first=[y for y in g.get(0,())]; true=None if 0 in first else go(first)
        if true is None: return 'conflict',n
        return ('must' if target in true else 'ruled out' if go([target]) is None else 'open'),n
