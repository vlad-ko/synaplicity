"""What may we conclude from silence? Plain Python, no packages.

reports    (id, source, when, known, audience)      something a source said happened. audience 0 is everyone
reversals  (report id, issued, known, active)       later withdrawn (0) or restored (1). The latest one issued counts
claims     (id, source, kind, first, last, known, withdrawn)   kind 'reports': every report from first to last has arrived
                                                     kind 'reversals': every reversal issued from first to last has arrived
policies   (source, first, last, audience)           public notice: here there may be reports only this audience can see"""
import bisect
class Log:
    def __init__(s,reports,reversals,claims,policies=()):
        s.by={}; s.rev={}; s.claims={}; s.policy={}; s.late={}; s.rep={}
        for r in reports: s.by.setdefault(r[1],[]).append(r); s.rep[r[0]]=r
        for v in s.by.values(): v.sort(key=lambda r:r[2])
        s.times={k:[r[2] for r in v] for k,v in s.by.items()}
        for i,issued,known,on in reversals: s.rev.setdefault(i,[]).append((issued,known,on)); s.late.setdefault(s.rep[i][1],[]).append((issued,known,i))
        for v in s.late.values(): v.sort()
        for c in claims: s.claims.setdefault((c[1],c[2]),[]).append(c)
        for v in s.claims.values(): v.sort(key=lambda c:c[3])
        s.first={k:[c[3] for c in v] for k,v in s.claims.items()}; s.long={k:max(c[4]-c[3] for c in v) for k,v in s.claims.items()}; s.broke={c[0]:s.broken(c) for v in s.claims.values() for c in v}
        for p in policies: s.policy.setdefault(p[0],[]).append(p)
        s.read=0
    def reports(s,source,a,b):
        t=s.times.get(source,[]); out=s.by.get(source,[])[bisect.bisect_left(t,a):bisect.bisect_right(t,b)]; s.read+=len(out); return out
    def sees(s,r,day,who): return r[3]<=day and r[4] in(0,who)
    def broken(s,c):
        """Who could notice, and when, that something this claim said had arrived came later. Worked out once."""
        _,src,kind,a,b,known,_=c; out={}
        if kind=='reports': late=((r[3],r[4]) for r in s.by.get(src,[])[bisect.bisect_left(s.times.get(src,[]),a):bisect.bisect_right(s.times.get(src,[]),b)])
        else: L=s.late.get(src,[]); late=((k,s.rep[i][4],s.rep[i][3]) for _,k,i in L[bisect.bisect_left(L,(a,)):bisect.bisect_left(L,(b+1,))]); late=((max(k,seen),who) for k,who,seen in late if k>known)
        for k,who in late:
            if k>known: out[who]=min(k,out.get(who,k))
        return out
    def holds(s,c,day,who):
        """A claim counts from the day it was made until it is withdrawn, or until something it said had already arrived arrives."""
        if c[5]>day or c[6] is not None and c[6]<=day: return False
        b=s.broke[c[0]]; return not(b.get(0,day+1)<=day or b.get(who,day+1)<=day)
    def gaps(s,source,kind,a,b,day,who):
        """The parts of a to b that no standing claim covers."""
        need=[(a,b)] if a<=b else []
        k=(source,kind); C=s.claims.get(k,[]); F=s.first.get(k,[])
        for c in C[bisect.bisect_left(F,a-s.long.get(k,0)):bisect.bisect_right(F,b)]:
            if not need: break
            s.read+=1
            if not any(c[3]<=y and c[4]>=x for x,y in need) or not s.holds(c,day,who): continue
            need=[p for x,y in need for p in([(x,y)] if c[3]>y or c[4]<x else [q for q in((x,c[3]-1),(c[4]+1,y)) if q[0]<=q[1]])]
        return sorted(need)
    def any(s,sources,first,last,day,who,at=None):
        """Was there a report in this window that still stood at the moment 'at', as far as this person could know on 'day'?
        Without 'at' it means right now, and then almost nothing is certain: a withdrawal may be on its way.
        -> ('present', proof) or ('absent', []) or ('unknown', why)"""
        at=day if at is None else min(at,day); why=[]; last=min(last,at)
        for src in sources:
            for r in s.reports(src,first,last):
                if not s.sees(r,day,who): continue
                known=[x for x in s.rev.get(r[0],()) if x[1]<=day and x[0]<=at]; s.read+=len(known); since,_,on=max(known,default=(r[2]-1,0,1)); gap=s.gaps(src,'reversals',since+1,at,day,who)
                if gap: why.append(dict(about=r[0],missing='later reversals',source=src,between=gap))
                elif on: return 'present',[r[0]]
        if first>last: return ('unknown',why) if why else ('absent',[])
        for src in sources:
            g=s.gaps(src,'reports',first,last,day,who)
            if g: why.append(dict(missing='reports',source=src,between=g))
            for p in s.policy.get(src,()):
                if p[3] not in(0,who) and p[1]<=last and p[2]>=first: why.append(dict(missing='not open to you',source=src,between=[(max(first,p[1]),min(last,p[2]))]))
        return ('unknown',why) if why else ('absent',[])
