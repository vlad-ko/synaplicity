"""The strongest ordinary database version I could build: compile the same data file to SQLite. One row per world, one column per name and moment.
Knowledge is a window over rows that look alike. Evidence filters early when nobody's knowledge is asked about."""
import sqlite3
from kernel import Model,Missing,Circular,facts,need,split,values
class Relational:
    def __init__(s,m): s.model=Model(m); s.rows=0
    def lit(s,x): return str(int(x)) if isinstance(x,(bool,int)) else "'"+x.replace("'","''")+"'"
    def join(s,op,a):
        if op=='if': return f'(CASE WHEN {a[0]} THEN {a[1]} ELSE {a[2]} END)'
        if op in('and','or'): return '('+f' {op.upper()} '.join(a)+')'
        if op=='not': return f'(NOT {a[0]})'
        if op in('=','<','<=','-','*'): return f'({a[0]}{op}{a[1]})'
        if op=='+': return '('+'+'.join(a)+')'
        if op in('min','max'): return f"{op}({','.join(a)})" if len(a)>1 else a[0]
        if op=='count': return '('+'+'.join(f'({x}<>0)' for x in a)+')'
        raise Missing(op)
    def work(s,e,t,f):
        if isinstance(e,(bool,int)): return s.lit(e)
        if isinstance(e,str): return f'"{f}{e}@{t}"' if e not in s.model.extra else f'"{e}"'
        if e[0]=='word': return s.lit(e[1])
        if e[0]=='fixed': return f'"{e[1]}"'
        if e[0]=='was':
            if t==0: raise Missing(e[1]+' before the beginning')
            return f'"{f}{e[1]}@{t-1}"'
        return s.join(e[0],[s.work(x,t,f) for x in e[1:]])
    def truth(s,e,f,db):
        if isinstance(e,(bool,int)): return s.lit(e)
        if isinstance(e,str):
            old,n,t=split(e); return f'"{n}"' if n in s.model.extra or n in s.model.unknowns and t is None and f=='a.' else f'"{"a." if old else f}{n}@{t or 0}"'
        if e[0]=='word': return s.lit(e[1])
        if e[0]=='knows':
            inner=s.truth(e[3],f,db); look=[f'"{f}{n}@{t}"' for n,t in s.model.watched(e[1],e[2])]; s.k+=1; c=f'k{s.k}'
            db.execute(f'CREATE TEMP TABLE w{s.n+1} AS SELECT *,min({inner}<>0) OVER ({"PARTITION BY "+",".join(look) if look else ""}) AS {c} FROM w{s.n}'); s.drop(db); return c
        return s.join(e[0],[s.truth(x,f,db) for x in e[1:]])
    def drop(s,db): db.execute(f'DROP TABLE w{s.n}'); s.n+=1
    def answer(s,q,limit=5_000_000):
        ch=q.get('change'); m=s.model; m.extra=(ch or {}).get('with',{})
        try:
            need(m,q['ask'],ch); told=facts(m,q); [need(m,x,None) for _,x in told]; frames=[('a.',m.frame(None))]+([('b.',m.frame(ch))] if ch else []); db=sqlite3.connect(':memory:'); s.n=s.k=0; names=m.ranges(m.extra); size=1
            for r in names.values(): size*=len(values(r))
            if size>limit: return dict(answer='stopped',worlds=size)
            s.rows=size; db.execute('CREATE TEMP TABLE w0 AS SELECT '+','.join(f'u{i}.column1 AS "{n}"' for i,n in enumerate(names))+' FROM '+','.join(f"(VALUES {','.join('('+s.lit(x)+')' for x in values(r))}) u{i}" for i,r in enumerate(names.values())))
            early='knows' not in str(q['ask']); pending=list(told)
            for f,frame in frames:

                for (n,t),e in frame:
                    s.batch=getattr(s,'batch',[])
                    s.batch.append((f'{f}{n}@{t}',s.work(e,t,f)))
                # names that use names of the same moment need an earlier column, so each layer is its own table
                done=set(x for x in names); layer=[]
                def flush():
                    nonlocal layer
                    if layer: db.execute(f'CREATE TEMP TABLE w{s.n+1} AS SELECT *,'+','.join(f'{x} AS "{c}"' for c,x in layer)+f' FROM w{s.n}'); s.drop(db); done.update(c for c,_ in layer); layer=[]
                for c,x in s.batch:
                    if any(f'"{o}"' in x for o,_ in layer): flush()
                    layer.append((c,x))
                flush(); s.batch=[]
                if early and f=='a.' and pending: db.execute(f'DELETE FROM w{s.n} WHERE NOT ('+' AND '.join(s.truth(x,'a.',db) for _,x in pending)+')'); pending=[]
            goal=s.truth(q['ask'],frames[-1][0],db); cond=[s.truth(x,'a.',db) for _,x in pending]+[f'"{n}"={s.lit(x)}' for n,x in q.get('pin',{}).items()]
            lo,hi=db.execute(f'SELECT min({goal}<>0),max({goal}<>0) FROM w{s.n}'+(' WHERE '+' AND '.join(cond) if cond else '')).fetchone(); db.close()
        except Missing as x: return dict(answer='no rule',name=str(x))
        except Circular as x: return dict(answer='circular',name=str(x))
        return dict(answer='contradiction' if lo is None else 'open' if lo!=hi else 'must' if lo else 'ruled out')
class Frontier(Relational):
    """What a careful database engineer would do. Work forward in time, compute only what the question needs, bring an unknown in when it is first used,
    drop it after its last use, filter as soon as evidence can be checked, and collapse worlds that look the same from here on."""
    def answer(s,q,limit=5_000_000):
        if 'knows' in str(q): return super().answer(q,limit)
        ch=q.get('change'); m=s.model; m.extra=(ch or {}).get('with',{})
        try: need(m,q['ask'],ch); told=facts(m,q); [need(m,x,None) for _,x in told]; fa=m.frame(None); fb=m.frame(ch) if ch else fa
        except Missing as x: return dict(answer='no rule',name=str(x))
        except Circular as x: return dict(answer='circular',name=str(x))
        ranges=m.ranges(m.extra); alias={}; ops={}
        def col(f,n,t): return alias.get((f,n,t),f'{f}{n}@{t}')
        def cols(e,f,t):
            if isinstance(e,str): return {col(f,e,t) if e not in m.extra else e}
            if not isinstance(e,list) or e[0]=='word': return set()
            if e[0]=='fixed': return {e[1]}
            if e[0]=='was': return {col(f,e[1],t-1)}
            return set().union(*[cols(x,f,t) for x in e[1:]])
        def text(e,f,t):
            if isinstance(e,(bool,int)): return s.lit(e)
            if isinstance(e,str): return f'"{col(f,e,t) if e not in m.extra else e}"'
            if e[0]=='word': return s.lit(e[1])
            if e[0]=='was':
                if t==0: raise Missing(e[1]+' before the beginning')
                return f'"{col(f,e[1],t-1)}"'
            return s.join(e[0],[text(x,f,t) for x in e[1:]])
        a=dict(fa); seq=[]
        try:
            for k in range(max(len(fa),len(fb))):
                for f,fr in (('a.',fa),('b.',fb)) if ch else (('a.',fa),):
                    (n,t),e=fr[k]
                    if isinstance(e,list) and e[0]=='fixed': alias[f,n,t]=e[1]; continue
                    if f=='b.' and a[n,t]==e and cols(e,'a.',t)==cols(e,'b.',t): alias[f,n,t]=col('a.',n,t); continue # the change has not reached this yet
                    c=f'{f}{n}@{t}'; seq.append((c,text(e,f,t),cols(e,f,t)))
        except Missing as x: return dict(answer='no rule',name=str(x))
        def state(e,f): # a statement names its own moments
            if isinstance(e,str): old,n,t=split(e); g='a.' if old else f; return f'"{n if n in m.extra else col(g,n,t or 0)}"',{n if n in m.extra else col(g,n,t or 0)}
            if isinstance(e,(bool,int)): return s.lit(e),set()
            if e[0]=='word': return s.lit(e[1]),set()
            p=[state(x,f) for x in e[1:]]; return s.join(e[0],[x for x,_ in p]),set().union(*[y for _,y in p])
        def parts(e): return [y for x in e[1:] for y in parts(x)] if isinstance(e,list) and e[0]=='and' else [e]
        goal,gc=state(q['ask'],'b.' if ch else 'a.'); checks=[state(x,'a.') for _,e in told for x in parts(e)]+[(f'"{n}"={s.lit(x)}',{n}) for n,x in q.get('pin',{}).items()]
        want=gc.union(*[c for _,c in checks]) if checks else set(gc); keep=[]
        for c,x,d in reversed(seq):
            if c in want: keep.append((c,x,d)); want|=d
        keep.reverse(); db=sqlite3.connect(':memory:'); db.execute('CREATE TEMP TABLE w0 AS SELECT 1 AS one'); s.n=0; have={'one'}; s.rows=1; peak=1
        def bring(names,cur): return ','.join([cur]+[f"(SELECT column1 AS \"{n}\" FROM (VALUES {','.join('('+s.lit(x)+')' for x in values(ranges[n]))}))" for n in names])
        i=0
        def layer(newcols,later):
            """One table: new columns, evidence that can now be checked, and only what is still needed afterwards, without duplicates."""
            nonlocal have,checks,peak
            uses=set().union(*[d for _,_,d in newcols]) if newcols else later; new=sorted(n for n in uses if n in ranges and n not in have); got=have|set(new); db.execute(f'CREATE TEMP TABLE x AS SELECT *'+''.join(f',{x} AS "{c}"' for c,x,_ in newcols)+f' FROM {bring(new,f"w{s.n}")}'); got|={c for c,_,_ in newcols}
            now=[c for c in checks if c[1]<=got]; checks=[c for c in checks if not c[1]<=got]; live=sorted((later|set().union(*[c[1] for c in checks]) if checks else later)&got); live=live or ['one']
            db.execute(f'CREATE TEMP TABLE w{s.n+1} AS SELECT DISTINCT '+','.join(f'"{c}"' for c in live)+' FROM x'+(' WHERE '+' AND '.join(c[0] for c in now) if now else '')); db.execute('DROP TABLE x'); s.drop(db); have=set(live)|{'one'} if 'one' in live else set(live); peak=max(peak,db.execute(f'SELECT count(*) FROM w{s.n}').fetchone()[0])
        while i<len(keep):
            b=[]; names=set(); new=set()
            while i<len(keep) and not keep[i][2]&names:
                fresh={n for n in keep[i][2] if n in ranges and n not in have}
                if b and len(new|fresh)>2 and fresh-new: break
                new|=fresh; b.append(keep[i]); names.add(keep[i][0]); i+=1
            later=set(gc).union(*[d for _,_,d in keep[i:]]) if i<len(keep) else set(gc); layer(b,later)
            if peak>limit: return dict(answer='stopped',worlds=peak)
        layer([],set(gc).union(*[c[1] for c in checks]) if checks else set(gc)); lo,hi=db.execute(f'SELECT min({goal}<>0),max({goal}<>0) FROM w{s.n}').fetchone(); db.close(); s.rows=peak
        return dict(answer='contradiction' if lo is None else 'open' if lo!=hi else 'must' if lo else 'ruled out')
