"""Silence inside evidence selection. 'Nothing arrived from these sources in this window' is a statement other records can use.

silences   statement -> (sources, first, last). True when the log proves silence, false when it proves a report, otherwise a gap.
at         every silence is about what still stood at this one moment"""
import os,sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../selection-claude',here+'/../uncertainty']
from select_evidence import Memory,Selector,Summary
class Silent(Selector):
    def __init__(s,rows,revisions,log,silences,at):
        """silences: tenant -> {statement: (sources, first, last)}"""
        s.log=log; s.sil=silences; s.at=at; s.virtual={}; extra=[]; n=0
        for t,S in silences.items():
            for q in S:
                for v in(1,0): n-=1; s.virtual[n]=(t,q,v); extra.append((n,t,0,0,0,q) if v else (n,t,0,0,q,0))
        super().__init__(Memory([*rows,*extra],revisions)); s.cells={}; s.rest={}; s.now=None
        for t,S in silences.items():
            cut={}
            for src,a,b in S.values():
                for x in src: cut.setdefault(x,set()).update((a,b+1))
            C=s.cells[t]={q:[(x,p,c-1) for x in src for p,c in zip(sorted(cut[x]),sorted(cut[x])[1:]) if a<=p and c-1<=b] for q,(src,a,b) in S.items()}; use={}
            for q,cs in C.items():
                for c in cs: use.setdefault(c,[]).append(q)
            s.rest[t]={q for v in use.values() if len(v)>1 for q in v} # statements that share part of a window
    def know(s,src,a,b,day,who):
        k=(tuple(src),a,b)
        if s.now!=(day,who): s.now=(day,who); s.memo={}
        if k not in s.memo: s.memo[k]=s.log.any(src,a,b,day,who,s.at)
        return s.memo[k]
    def visible(s,r,day,who):
        if r[0]>=0: return super().visible(r,day,who)
        t,q,v=s.virtual[r[0]]
        if s.force and s.force[0]==q: return s.force[1]==v
        return s.know(*s.sil[t][q],day,who)[0]==('absent' if v else 'present')
    force=None; linked=True
    def ask(s,tenant,day,who,target):
        a,p,looked=super().ask(tenant,day,who,target)
        if a=='conflict' or not s.linked or not any(s.know(*s.sil[tenant][q],day,who)[0]=='unknown' for q in s.rest.get(tenant,())): return a,p,looked
        # Gaps that share part of a window are not independent. Work forward with the shared parts as statements of their own.
        for start,name in(((),'conflict'),((target,),'ruled out')) if a=='open' else (((),'conflict'),):
            r=s.forward(tenant,day,who,start,looked,target)
            if r is not None and not(r=='target' and a!='open'): return ('must' if r=='target' else name),[],looked
        return a,p,looked
    def forward(s,t,day,who,start,looked,target):
        """Everything that follows. 0 reached: impossible. All rules have one conclusion, so working forward misses nothing."""
        C=s.cells[t]; left={q:set(c) for q,c in C.items()}; of={}; seen=set(); todo=[]
        for q,cs in C.items():
            for c in cs: of.setdefault(c,[]).append(q)
        for c in of:
            k=s.know((c[0],),c[1],c[2],day,who)[0]
            if k=='absent': todo.append(c)
        never={c for c in of if s.know((c[0],),c[1],c[2],day,who)[0]=='present'}; todo+=start
        for r in s.store.leaving(t,0):
            looked[r[0]]=r
            if s.visible(r,day,who): todo.append(r[4])
        while todo:
            x=todo.pop()
            if x==0 or x in never: return 'impossible'
            if x in seen: continue
            seen.add(x)
            if isinstance(x,tuple):
                for q in of[x]:
                    left[q].discard(x)
                    if not left[q]: todo.append(q)
                continue
            todo+=C.get(x,())
            for r in s.store.leaving(t,x):
                looked[r[0]]=r
                if s.visible(r,day,who): todo.append(r[4])
        return 'target' if not start and target in seen else None
    def gaps(s,tenant,day,who,target):
        """For an open question: each gap that was in the way, and the answer if it turns out quiet, or not quiet."""
        a,_,looked=s.ask(tenant,day,who,target); out={}
        if a!='open': return a,out
        for q in sorted({s.virtual[i][1] for i in looked if i<0}):
            if s.know(*s.sil[tenant][q],day,who)[0]!='unknown': continue
            out[q]=[]
            for v in(1,0):
                s.force=(q,v)
                try: out[q].append(s.ask(tenant,day,who,target)[0])
                finally: s.force=None
        return a,out
