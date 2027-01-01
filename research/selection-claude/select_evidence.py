"""Leave out only what provably cannot matter.

A record (a, b) says: if a then b. a=0 states b outright. b=0 forbids a. Each has a tenant, a day it became known, an audience and revisions.
The summary ignores time, audience and revisions, so it covers more than any one question can see. A withdrawal or a restoration never makes it wrong.
Only a new record can, and then it grows."""
import bisect,sqlite3
from array import array
class Memory:
    """Everything in plain arrays inside the process. For embedded use: no server, no files, no packages."""
    def __init__(s,rows,revisions):
        s.rows={}; s.after={}; s.before={}; s.revs={}
        for i,t,k,w,a,b in rows: s.rows[i]=(t,k,w,a,b); s.after.setdefault((t,a),array('q')).append(i); s.before.setdefault((t,b),array('q')).append(i)
        for i,k,on in revisions: s.revs.setdefault(i,[]).append((k,on))
        for r in s.revs.values(): r.sort(key=lambda x:x[0])
    def tenants(s): return sorted({t for t,_ in s.after})
    def leaving(s,t,a): return [(i,)+s.rows[i][1:] for i in s.after.get((t,a),())]
    def entering(s,t,b): return [(i,)+s.rows[i][1:] for i in s.before.get((t,b),())]
    def history(s,i): return s.revs.get(i,())
class Sqlite:
    """The same four questions asked of a database file with two indexes."""
    def __init__(s,path): s.d=sqlite3.connect(f'file:{path}?mode=ro',uri=True); s.revs={}; [s.revs.setdefault(i,[]).append((k,on)) for i,k,on in s.d.execute('SELECT id,known,active FROM revisions ORDER BY known,rowid')]
    def tenants(s): return [t for t, in s.d.execute('SELECT DISTINCT tenant FROM events ORDER BY 1')]
    def leaving(s,t,a): return s.d.execute('SELECT id,known,audience,a,b FROM events WHERE tenant=? AND a=?',(t,a)).fetchall()
    def entering(s,t,b): return s.d.execute('SELECT id,known,audience,a,b FROM events WHERE tenant=? AND b=?',(t,b)).fetchall()
    def history(s,i): return s.revs.get(i,())
class Summary:
    """For each tenant: what could ever be true, what could ever be ruled out, and the records that could ever join the two into a conflict."""
    def __init__(s,store):
        s.true={}; s.doomed={}; s.core={}
        for t in store.tenants():
            T=s.true[t]=s.reach(lambda x:[r[4] for r in store.leaving(t,x)]); D=s.doomed[t]=s.reach(lambda x:[r[3] for r in store.entering(t,x)]); both=T&D; core={}
            for x in both:
                for r in [*store.leaving(t,x),*store.entering(t,x)]:
                    if (r[3]==0 or r[3] in both) and (r[4]==0 or r[4] in both): core[r[0]]=r
            s.core[t]=list(core.values())
    @staticmethod
    def reach(step):
        seen=set(); todo=[0]
        while todo:
            for y in step(todo.pop()):
                if y and y not in seen: seen.add(y); todo.append(y)
        return seen
class Selector:
    def __init__(s,store,summary=None): s.store=store; s.sum=summary or Summary(store)
    def visible(s,r,day,who):
        i,known,audience=r[:3]
        if known>day or audience not in(0,who): return False
        on=1
        for k,a in s.store.history(i):
            if k<=day: on=a
        return bool(on)
    def ask(s,tenant,day,who,target):
        """-> (answer, the records that prove it, every record looked at). An open answer rests on everything it looked at."""
        looked={}; T,D=s.sum.true[tenant],s.sum.doomed[tenant]
        def use(r): looked[r[0]]=r; return s.visible(r,day,who)
        out={}
        for r in s.sum.core[tenant]:
            if use(r): out.setdefault(r[3],[]).append(r)
        p=s.walk(0,lambda x:[(r,r[4]) for r in out.get(x,())])
        if p: return 'conflict',p,looked
        if target in T:
            p=s.walk(target,lambda x:[(r,r[3]) for r in s.store.entering(tenant,x) if (r[3]==0 or r[3] in T) and use(r)])
            if p: return 'must',p[::-1],looked
        if target in D:
            p=s.walk(target,lambda x:[(r,r[4]) for r in s.store.leaving(tenant,x) if (r[4]==0 or r[4] in D) and use(r)])
            if p: return 'ruled out',p,looked
        return 'open',[],looked
    @staticmethod
    def walk(start,step):
        """Shortest chain of records from start to a plain statement (0)."""
        came={start:None}; todo=[start]
        for x in todo:
            for r,y in step(x):
                if y==0:
                    path=[r]
                    while came[x]: r,x=came[x]; path.append(r)
                    return path[::-1]
                if y not in came: came[y]=(r,x); todo.append(y)
        return None
def target_only(sel,tenant,day,who,target):
    """The tempting shortcut: follow only what connects to the target."""
    up=sel.walk(target,lambda x:[(r,r[3]) for r in sel.store.entering(tenant,x) if sel.visible(r,day,who)]); down=sel.walk(target,lambda x:[(r,r[4]) for r in sel.store.leaving(tenant,x) if sel.visible(r,day,who)]); return 'conflict' if up and down else 'must' if up else 'ruled out' if down else 'open'
def reduced(d):
    """Load once, keep only records that could matter to some question on some day for someone, and forget the rest. Needs NumPy.
    -> (Selector, records kept, records read)"""
    import numpy as np
    R=np.array(d.execute('SELECT id,tenant,known,audience,a,b FROM events').fetchall(),dtype=np.int64); keep=np.zeros(len(R),bool); S=Summary.__new__(Summary); S.true={}; S.doomed={}; S.core={}
    for t in np.unique(R[:,1]):
        m=np.nonzero(R[:,1]==t)[0]; a,b=R[m,4],R[m,5]; n=int(max(a.max(),b.max()))+1
        def spread(x,y):
            on=np.zeros(n,bool); on[0]=True; c=0
            while True:
                hit=on[x]&(y>0); on[y[hit]]=True; k=int(on.sum())
                if k==c: return on
                c=k
        T,D=spread(a,b),spread(b,a); use=(T[a]&T[b])|(D[a]&D[b]); keep[m[use]]=True; both=T&D; c=m[both[a]&both[b]]; t=int(t); S.true[t]=set(np.nonzero(T)[0][1:].tolist()); S.doomed[t]=set(np.nonzero(D)[0][1:].tolist()); S.core[t]=[(int(r[0]),int(r[2]),int(r[3]),int(r[4]),int(r[5])) for r in R[c]]
    return Selector(Memory(map(tuple,R[keep].tolist()),d.execute('SELECT id,known,active FROM revisions ORDER BY known,rowid')),S),int(keep.sum()),len(R)
