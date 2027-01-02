"""Everything at once: which statements can no longer change? After Eichelberger (1965), with a third value for 'may still change'.

One run settles every statement together. It is careful in one direction only: what it calls settled is settled, and it may miss some.
Statements only. Comparisons between quantities are not covered."""
import os,sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../scope',here+'/../relations']
CLASH='clash'
class Whole:
    def __init__(s,rules,maybe,fixed=()):
        """rules: (heads, needs, unless). maybe[i]: a late service could still add, change or withdraw this rule. fixed: rules nobody can dispute."""
        s.id={}; s.R=[]; g=lambda x:s.id.setdefault(x,len(s.id)); s.clash=g(CLASH); s.maybe=[]; s.fixed=[]; fixed=set(fixed)
        for i,(H,N,U) in enumerate(rules):
            for h in H: s.R.append((g(h),tuple({g(x) for x in N}),tuple({g(x) for x in U}))); s.maybe.append(bool(maybe[i])); s.fixed.append(i in fixed)
        n=len(s.id); s.use=[[] for _ in range(n)]; s.by=[[] for _ in range(n)]; s.free=[]
        for i,(h,N,U) in enumerate(s.R):
            s.by[h].append(i)
            for x in N: s.use[x].append(i)
            if not N: s.free.append(i)
        s.run()
    def follow(s,ok):
        """Everything that follows from the allowed rules."""
        left=[len(r[1]) for r in s.R]; got=bytearray(len(s.id)); todo=[s.R[i][0] for i in s.free if ok[i]]; R=s.R; use=s.use
        while todo:
            x=todo.pop()
            if got[x]: continue
            got[x]=1
            for i in use[x]:
                left[i]-=1
                if not left[i] and ok[i]: todo.append(R[i][0])
        return got
    def run(s):
        loose=list(s.maybe); R=s.R; s.rounds=0; out=set()
        while True:
            high=bytearray(b'\1')*len(s.id); low=None
            while True:
                s.rounds+=1; a=s.follow([not loose[i] and not any(high[u] for u in r[2]) for i,r in enumerate(R)]); may=[not any(a[u] for u in r[2]) for r in R]; b=s.follow(may)
                if a==low and b==high: break
                low,high=a,b
            # two things that may both hold, and may not both hold: whatever supports either could be given up
            new=[]; todo=[x for i in s.by[s.clash] if may[i] and all(high[x] for x in R[i][1]) for x in R[i][1]]; seen=set()
            while todo:
                x=todo.pop()
                if x in seen: continue
                seen.add(x)
                for i in s.by[x]:
                    if may[i] and all(high[n] for n in R[i][1]):
                        todo+=R[i][1]
                        if not loose[i] and not s.fixed[i]: new.append(i)
            if not new: break
            for i in new: loose[i]=True
        s.low=low; s.high=high; s.loose=loose
    def says(s,x):
        """-> 'follows', "doesn't follow", or None: may still change, or depends on who is right."""
        i=s.id.get(x)
        return "doesn't follow" if i is None or not s.high[i] else 'follows' if s.low[i] else None
def from_desk(D,day):
    """#88's own tables, read whole."""
    net,tag,shapes,held,late,freed=D.ready(day); R=[]; M=[]; F=[]
    for r,w,t in zip(net.rules,net.switch,tag):
        if t and t[0]=='held' and t[1] not in freed: continue
        if t and t[0]=='shape' and r[0]==(CLASH,) and not r[1]: continue # an objection has to name something
        if w is None and not t: F.append(len(R))
        R.append(r); M.append(bool(t))
    return Whole(R,M,F)
