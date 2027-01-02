"""Conclusions as reasons with switches. Plain Python. The solver is imported only for groups, NumPy and SciPy only for ranges of chance.

A switch is anything that can be on or off: a record, an assumption, a translation between two models.
A reason says: if all of these hold, so does this. Statements are names. A statement with several reasons needs only one."""
class Reasons:
    def __init__(s,reasons=()):
        s.name=[]; s.id={}; s.into=[]; s.out=[]; s.body=[]; s.head=[]; s.given=[]
        for head,body in reasons: s.add(head,body)
    def n(s,x):
        if x not in s.id: s.id[x]=len(s.name); s.name.append(x); s.into.append([]); s.out.append([])
        return s.id[x]
    def add(s,head,body):
        r=len(s.body); h=s.n(head); b=sorted({s.n(x) for x in body}); s.head.append(h); s.body.append(b); s.into[h].append(r)
        if not b: s.given.append(h)
        for x in b: s.out[x].append(r)
        return r
    def near(s,goal):
        """Only what could bear on the goal."""
        g=s.id.get(goal); seen={g}-{None}; todo=list(seen)
        while todo:
            for r in s.into[todo.pop()]:
                for x in s.body[r]:
                    if x not in seen: seen.add(x); todo.append(x)
        return seen
    def close(s,on,only=None):
        """Everything that follows, in an order where each has a reason before it. Loops can't hold themselves up."""
        need={}; got={}; todo=[]
        for x in on:
            i=s.id.get(x)
            if i is not None and i not in got and (only is None or i in only): got[i]=len(got); todo.append(i)
        for h in s.given:
            if h not in got and (only is None or h in only): got[h]=len(got); todo.append(h)
        k=0
        while k<len(todo):
            for r in s.out[todo[k]]:
                h=s.head[r]
                if only is not None and h not in only: continue
                need[r]=need.get(r,len(s.body[r]))-1
                if need[r]==0 and h not in got: got[h]=len(got); todo.append(h)
            k+=1
        return got
    def holds(s,goal,on): return s.id.get(goal) in s.close(on)
    # ---- one pass ----
    def without(s,goal,on,track=None):
        """Every single switch (or tracked statement) that all ways of reaching the goal go through. None if the goal doesn't hold."""
        near=s.near(goal); got=s.close(on,near); g=s.id.get(goal)
        if g not in got: return None
        sw={s.id[x] for x in on if x in s.id}; bits=[i for i in got if (i in sw if track is None else track=='statements')]; bit={i:1<<k for k,i in enumerate(bits)}; L={}; order=sorted(got,key=got.get); change=True; rounds=0
        while change:
            change=False; rounds+=1
            for i in order:
                if i in sw: v=bit.get(i,0) # it stands on its own, whatever else supports it
                else:
                    v=None
                    for r in s.into[i]:
                        b=s.body[r]
                        if any(x not in got for x in b): continue
                        known=[L[x] for x in b if x in L]
                        if len(known)<len(b): continue # not worked out yet: no restriction so far
                        w=0
                        for x in known: w|=x
                        v=w if v is None else v&w
                    if v is None: continue
                    v|=bit.get(i,0)
                if L.get(i)!=v: L[i]=v; change=True
        s.rounds=rounds; v=L[g]; return [s.name[i] for i in bits if v&bit[i]]
    def would(s,goal,on,offers):
        """Every single missing switch that would establish the goal on its own."""
        near=s.near(goal); got=s.close(on,near); g=s.id.get(goal); offers=[x for x in offers if x in s.id and s.id[x] in near and s.id[x] not in got]
        if g in got or g is None: return []
        full=(1<<len(offers))-1; L=dict.fromkeys(got,full); todo=[]
        for k,x in enumerate(offers): i=s.id[x]; L[i]=L.get(i,0)|1<<k; todo.append(i)
        while todo:
            i=todo.pop()
            for r in s.out[i]:
                h=s.head[r]
                if h not in near or h in got: continue
                w=full
                for x in s.body[r]:
                    w&=L.get(x,0)
                    if not w: break
                if w&~L.get(h,0): L[h]=L.get(h,0)|w; todo.append(h)
        v=L.get(g,0); return [x for k,x in enumerate(offers) if v>>k&1]
    def hopeless(s,goal,on,offers): return s.id.get(goal) not in s.close([*on,*offers],s.near(goal))
    # ---- groups ----
    def breaks(s,goal,on,fixed=()):
        """A smallest group of switches whose loss together ends the goal. Solver: any state closed under the reasons, goal false, fewest switches off."""
        from pysat.formula import WCNF
        from pysat.examples.rc2 import RC2
        near=s.near(goal); got=s.close(on,near); g=s.id.get(goal)
        if g not in got: return []
        w=WCNF(); w.append([-(g+1)]); sw=[s.id[x] for x in on if s.id.get(x) in near]; fixed={s.id[x] for x in fixed if x in s.id}
        for i in got:
            for r in s.into[i]:
                if all(x in got for x in s.body[r]): w.append([i+1]+[-(x+1) for x in s.body[r]])
        for i in sw: w.append([i+1]) if i in fixed else w.append([i+1],weight=1)
        with RC2(w,solver='g4',adapt=True,exhaust=True,minz=True) as R: m=R.compute()
        if m is None: return None
        m=set(m); return sorted(s.name[i] for i in sw if -(i+1) in m)
    def builds(s,goal,on,offers,most=100000):
        """A smallest group of missing switches that together establish the goal. Each failed try yields a set at least one of which is needed."""
        from pysat.examples.hitman import Hitman
        near=s.near(goal); g=s.id.get(goal); got=s.close(on,near)
        if g in got: return []
        offers=[x for x in offers if s.id.get(x) in near and s.id[x] not in got]
        if g not in s.close([*on,*offers],near): return None
        with Hitman(solver='g4',htype='sorted') as H:
            pick=[]
            for _ in range(most):
                have=s.close([*on,*pick],near)
                if g in have: return sorted(pick)
                # a switch is harmless to add if the goal still fails. What can't be added all at once must be hit
                keep=list(pick); rest=[x for x in offers if x not in pick]; step=max(1,len(rest)//2)
                while rest:
                    t=rest[:step]
                    if g not in s.close([*on,*keep,*t],near): keep+=t; rest=rest[step:]
                    elif step==1: rest=rest[1:]
                    else: step=max(1,step//2)
                H.hit([x for x in offers if x not in set(keep)]); pick=H.get()
class Live:
    """Keeps every conclusion up to date as switches change. Takes away what might be affected, then puts back what still has a reason."""
    def __init__(s,R,on):
        s.R=R; s.on={R.n(x) for x in on}; s.have=set(R.close([R.name[i] for i in s.on])); s.touched=0
    def ok(s,r): return all(x in s.have for x in s.R.body[r])
    def put(s,todo):
        todo=list(todo)
        while todo:
            i=todo.pop()
            for r in s.R.out[i]:
                h=s.R.head[r]
                if h not in s.have and s.ok(r): s.have.add(h); todo.append(h); s.touched+=1
    def set(s,x,on):
        R=s.R; i=R.n(x); s.touched=0
        if on==(i in s.on): return
        if on:
            s.on.add(i)
            if i not in s.have: s.have.add(i); s.touched+=1; s.put([i])
            return
        s.on.discard(i); gone={i}; todo=[i]
        while todo:
            for r in R.out[todo.pop()]:
                h=R.head[r]
                if h in s.have and h not in gone and h not in s.on and s.ok(r): gone.add(h); todo.append(h)
        s.have-=gone; s.touched=len(gone); back=[h for h in gone if any(s.ok(r) for r in R.into[h])]; s.have.update(back); s.put(back)
    def holds(s,x): return s.R.id.get(x) in s.have
