"""Combine, Forget, Swap. A situation is many small pieces, and an answer is what is left after forgetting everything nobody asked about.

Every rule becomes pieces that mention at most four things. Identical pieces are stored once, so swapping a rule leaves everything it does
not reach physically the same, and partial results about those parts can be used again."""
import heapq,itertools,math,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','common'))
from kernel import Model,Missing,Circular,combine as work,facts,need,refs,split,values
from scalars import Could
class TooBig(Exception): pass
def before(e):
    """Names a rule needs from one moment earlier."""
    if not isinstance(e,list) or e[0] in('word','fixed'): return set()
    return {e[1]} if e[0]=='was' else set().union(*[before(x) for x in e[1:]]) if len(e)>1 else set()
class Situation:
    LIMIT=300_000; ROOM=3_000_000
    def __init__(s,m,remember=True):
        s.model=Model(m) if isinstance(m,dict) else m; s.kids=[]; s.dom=[]; s.table=[]; s.same={}; s.where=[]; s.now=('',0,0); s.leaf={}; s.remember=remember; s.kept={}; s.ids={}; s.data={}; s.base=None; s.rule={}; s.told=set(); s.cleared=0; s.calm={}; s.cells=0; s.built=s.reused=s.rows=s.widest=0
    # ---- pieces ----
    def node(s,key,kids,dom,table):
        if key in s.same: return s.same[key]
        i=len(s.kids); s.kids.append(kids); s.dom.append(dom); s.table.append(table); s.where.append(s.now+(i,)); s.same[key]=i; return i
    def const(s,x): return s.node(('const',type(x).__name__,x),(),(x,),None)
    def unknown(s,n,r): s.leaf[n]=i=s.node(('unknown',n,str(r)),(),tuple(values(r)),None); return i
    def op(s,op,a):
        """One rule of arithmetic or logic over things that already exist. Long lists are worked out one item at a time, so that no piece mentions many things."""
        if op=='count': a=[s.op('if',[x,s.const(1),s.const(0)]) for x in a]; op='+'
        if op in('and','or','+','min','max'):
            if not a: return s.const(op=='and')
            if len(a)>2:
                x=s.op(op,a[:2])
                for y in a[2:]: x=s.op(op,[x,y])
                return x
            if len(a)==1 and op in('+','min','max'): return a[0]
        key=(op,tuple(a))
        if key in s.same: return s.same[key]
        free=sorted({x for x in a if len(s.dom[x])>1}); at={x:i for i,x in enumerate(free)}; fixed=[s.dom[x][0] if x not in at else None for x in a]; size=1
        for x in free: size*=len(s.dom[x])
        if size>s.LIMIT: raise TooBig(f'one rule, {size} rows')
        t={c:work(op,[c[at[x]] if x in at else f for x,f in zip(a,fixed)]) for c in itertools.product(*[s.dom[x] for x in free])}; out=set(t.values())
        if len(out)==1: i=s.const(out.pop())
        elif len(free)==1 and all(c[0]==v and type(c[0]) is type(v) for c,v in t.items()): i=free[0]
        else: i=s.node(('table',tuple(free),tuple(t.items())),tuple(free),tuple(sorted(out,key=lambda x:(str(type(x)),x))),t)
        s.same[key]=i; return i
    def expr(s,e,now,was):
        if isinstance(e,(bool,int)): return s.const(e)
        if isinstance(e,str): return now(e)
        if e[0]=='word': return s.const(e[1])
        if e[0]=='was': return was(e[1])
        if e[0]=='fixed': return s.leaf[e[1]]
        return s.op(e[0],[s.expr(x,now,was) for x in e[1:]])
    def history(s,change=None):
        """Every rule at every moment, for the original rules or with a change. Only what the change reaches is worked out again. Everything else is the same piece."""
        m=s.model; extra=(change or {}).get('with',{}); m.extra=extra
        for n,r in m.ranges(extra).items(): s.now=(n,0,0); s.unknown(n,r)
        if s.base is None:
            m.extra={}; f=m.frame(None); m.extra=extra; v={}
            s.base=(v,[k for k,_ in f],dict(f)); s.uses={}
            for (n,t),e in f:
                s.work(v,n,t,e,0)
                for r in refs(e,True): s.uses.setdefault(r,set()).add(n)
                for r in before(e): s.uses.setdefault(r,set()).add(n)
        v,order,rule=s.base
        if not change or not change.get('set'): return v
        new=change['set']; first=change.get('from',0); hit=set(new); todo=list(new)
        for n in new:
            if n not in s.model.unknowns and n not in s.model.rules: raise Missing(n)
        while todo: # names the change could ever reach
            for x in s.uses.get(todo.pop(),()):
                if x not in hit: hit.add(x); todo.append(x)
        b=dict(v); now={}
        for t in range(first,m.steps+1):
            done=set(); open_=set(); rules={n:(new[n] if n in new else rule[n,t]) for n in hit}
            def visit(n):
                if n in done or n not in rules: return
                if n in open_: raise Circular(n)
                open_.add(n)
                for r in sorted(refs(rules[n],True)) if not(isinstance(rules[n],list) and rules[n][0]=='fixed') else []:
                    if r not in extra:
                        if (r,t) not in v: raise Missing(r)
                        visit(r)
                open_.discard(n); done.add(n); e=rules[n]
                if n in new or any(b[x,t]!=v[x,t] for x in refs(e,True) if (x,t) in v) or t and any(b[x,t-1]!=v[x,t-1] for x in before(e)): s.work(b,n,t,e,1)
                else: b[n,t]=v[n,t]
            for n in rules: visit(n)
        return b
    def work(s,v,n,t,e,tag):
        s.now=(n,t,tag)
        def was(x):
            if t==0: raise Missing(x+' before the beginning')
            return v[x,t-1]
        v[n,t]=s.expr(e,lambda k:v[k,t] if (k,t) in v else s.leaf[k],was)
    def say(s,e,a,b):
        """A statement, as one more thing. Knowing is forgetting what the person cannot see and checking that nothing else could be true."""
        if isinstance(e,(bool,int)): return s.const(e)
        if isinstance(e,str): old,n,t=split(e); v=a if old else b; return v[n,t or 0] if (n,t or 0) in v else s.leaf[n]
        if e[0]=='word': return s.const(e[1])
        if e[0]=='knows':
            inner=s.say(e[3],a,b); inner=s.op('not',[s.op('not',[inner])]); seen=sorted({b[x] for x in s.model.watched(e[1],e[2])}); seen=[x for x in seen if len(s.dom[x])>1]
            if len(s.dom[inner])==1: return s.const(bool(s.dom[inner][0]))
            left=s.forget([s.held(inner,False)],set(seen)); s.now=('knows',0,0); parts=[]
            for scope,t in left:
                if not scope: 
                    if not t: return s.const(True)
                    continue
                table={c:c in t for c in itertools.product(*[s.dom[x] for x in scope])}
                if len(table)>s.LIMIT: raise TooBig('what one person sees')
                parts.append(s.const(table.popitem()[1]) if len(set(table.values()))==1 else s.node(('table',scope,tuple(table.items())),scope,(False,True),table))
            return s.op('not',[s.op('and',parts)]) if parts else s.const(False)
        return s.op(e[0],[s.say(x,a,b) for x in e[1:]])
    def held(s,i,x):
        """A piece that keeps only the worlds where thing i has value x."""
        return (('held',i,x),(i,) if len(s.dom[i])>1 else (),{(x,) if len(s.dom[i])>1 else ():None} if x in s.dom[i] else {})
    # ---- forgetting ----
    def reach(s,start):
        todo=list(start); got=set()
        while todo:
            i=todo.pop()
            if i not in got: got.add(i); todo+=s.kids[i]
        return got
    def intern(s,key,scope,data):
        if key not in s.ids: s.ids[key]=len(s.ids); s.data[s.ids[key]]=(scope,data); s.cells+=len(data)*(1+len(scope))
        return s.ids[key]
    def gather(s,held,keep,K,weights):
        """All the pieces that could matter, as (id, scope, rows)."""
        used=s.reach([i for _,sc,_ in held for i in sc]+list(keep)); out=[]; name={i:n for n,i in s.leaf.items()}
        for i in used:
            if s.kids[i]:
                key=(K.name,'rule',i)
                if key not in s.ids: s.rule[s.intern(key,s.kids[i]+(i,),{c+(v,):K.one for c,v in s.table[i].items()})]=i
                out.append(s.ids[key])
            elif len(s.dom[i])>1:
                w=(weights or {}).get(name.get(i)); 
                if w: out.append(s.intern((K.name,'unknown',i,tuple(w.items())),(i,),{(x,):w[x] for x in s.dom[i] if w[x]!=K.zero}))
                else: out.append(s.intern((K.name,'unknown',i),(i,),{(x,):K.one for x in s.dom[i]}))
        for key,sc,rows in held:
            i=s.intern((K.name,)+key,sc,{c:K.one if x is None else x for c,x in rows.items()}); out.append(i)
            if K is Could and not keep.intersection(sc): s.told.add(i)
        return out,used
    def settle(s,ids,keep,only=None):
        """Evidence often fixes things at once. Drop every row that cannot survive, and everything that has only one value left."""
        tell=tuple(sorted(i for i in ids if i in s.told)); known=s.calm.get(tell) if s.remember else None; kept={} if known is None else known[0]; old=() if known is None else known[1]
        sets={v:z for v,z in kept.items()}; at={}; small=set(); todo=[]
        for i in ids:
            sc,rows=s.data[i]; p=1
            for v in sc:
                if v not in sets: sets[v]=set(s.dom[v])
                at.setdefault(v,[]).append(i)
                if v in kept and len(kept[v])<len(s.dom[v]): small.add(v)
            for v in sc[:-1]: p*=len(s.dom[v])
            if i not in old and (len(rows)<p or len(sc)<2 or any(v in small for v in sc)): todo.append(i)
        waiting=set(todo); todo=[(s.data[i][0][-1] if s.data[i][0] else -1,i) for i in todo]; heapq.heapify(todo)
        while todo:
            i=heapq.heappop(todo)[1]; waiting.discard(i); sc,rows=s.data[i]; ok=[sets[v] for v in sc]; seen=[set() for _ in sc]; r=s.rule.get(i); p=1
            if r is not None:
                for v in sc[:-1]: p*=len(sets[v])
            if r is not None and p<len(rows): t=s.table[r]; look=[c+(t[c],) for c in itertools.product(*ok[:-1])] # only the inputs still possible
            else: look=rows
            for c in look:
                for x,o in zip(c,ok):
                    if x not in o: break
                else:
                    for x,z in zip(c,seen): z.add(x)
            for v,z in zip(sc,seen):
                if len(z)<len(sets[v]):
                    sets[v]=z; small.add(v)
                    for j in at[v]:
                        if j not in waiting: waiting.add(j); heapq.heappush(todo,(s.data[j][0][-1],j))
        if only is not None: only.update(sets); return
        out=[]
        for i in ids:
            sc,rows=s.data[i]; cut=[v for v in sc if v in small]
            if not cut: out.append(i); continue
            key=('settled',i,tuple((v,frozenset(sets[v]),v in keep) for v in cut))
            if key not in s.ids:
                stay=[k for k,v in enumerate(sc) if len(sets[v])>1 or v in keep]; ok=[sets[v] for v in sc]; s.intern(key,tuple(sc[k] for k in stay),{tuple([c[k] for k in stay]):w for c,w in rows.items() if all(x in o for x,o in zip(c,ok))})
            out.append(s.ids[key])
        return out,{v:len(z) for v,z in sets.items()}
    def price(s,things):
        p=1
        for i in things: p*=len(s.dom[i])
        return p
    def forget(s,held,keep=frozenset(),K=Could,weights=None):
        """Forget everything except keep. Returns the pieces that remain."""
        if s.cells>s.ROOM: s.ids={}; s.data={}; s.rule={}; s.calm={}; s.told=set(); s.cells=0; s.cleared+=1 # full. Start the collection again, never the meaning
        ids,_=s.gather(held,keep,K,weights)
        if s.remember and K is Could: # what the evidence settles on its own is the same for every alternative
            tell=tuple(sorted(i for i in ids if i in s.told))
            if tell and tell not in s.calm:
                only=[h for h in held if (K.name,)+h[0] in s.ids and s.ids[(K.name,)+h[0]] in s.told]; some,_=s.gather(only,frozenset(),K,weights); sets={}; s.settle(some,frozenset(),sets); s.calm[tell]=(sets,frozenset(some))
        ids,size=s.settle(ids,keep); return s.sweep(ids,size,keep,K)
    def guess(s,v,group,size):
        """Roughly how big the table gets if v is forgotten next: start small, and multiply by how many rows each further piece adds."""
        if len(group)>10: return 1e9*len(group) # something everything touches waits until its neighbours are gone
        ps=sorted([s.data[i] for i in group],key=lambda p:len(p[1])); sc=set(ps[0][0]); n=len(ps[0][1]); rest=ps[1:]; top=n
        while rest:
            best=None
            for k,(c,r) in enumerate(rest):
                f=len(r)
                for x in c:
                    if x in sc: f/=size[x]
                if best is None or f<best[0]: best=(f,k)
            f,k=best; n*=f; sc|=set(rest.pop(k)[0]); p=1
            for x in sc: p*=size[x]
            n=min(n,p); top=max(top,n)
        p=1
        for x in sc:
            if x!=v: p*=size[x]
        return top+min(n,p)
    def sweep(s,ids,size,keep,K):
        at={}; live={}
        for i in ids:
            live[i]=s.data[i][0]
            for v in live[i]: at.setdefault(v,set()).add(i)
        cost={v:s.guess(v,g,size) for v,g in at.items() if v not in keep}; heap=[(c,v) for v,c in cost.items()]; heapq.heapify(heap)
        while heap:
            c,v=heapq.heappop(heap)
            if cost.get(v)!=c: continue
            del cost[v]; group=sorted(at.pop(v,()))
            if not group: continue
            key=(K.name,'forget',v,tuple(group))
            if s.remember and key in s.ids: n=s.ids[key]; s.reused+=1
            else: scope,rows=s.join([s.data[i] for i in group],v,K,size); s.built+=1; s.rows+=len(rows); s.widest=max(s.widest,len(rows)); n=s.intern(key,scope,rows)
            touched=set()
            for i in group:
                for u in live.pop(i):
                    if u!=v: at[u].discard(i); touched.add(u)
            live[n]=s.data[n][0]
            for u in live[n]: at.setdefault(u,set()).add(n)
            for u in touched:
                if u in cost:
                    x=s.guess(u,at[u],size) if at[u] else 0
                    if x!=cost[u]: cost[u]=x; heapq.heappush(heap,(x,u))
        return [s.data[i] for i in live]
    def join(s,ps,v,K,size):
        """Combine the pieces that mention v, then forget v."""
        ps=sorted(ps,key=lambda p:len(p[1])); scope,rows=ps[0]; rest=ps[1:]
        while rest:
            have=set(scope); j=min(range(len(rest)),key=lambda j:len(rest[j][1])/math.prod([size[x] for x in rest[j][0] if x in have])); sc,rs=rest.pop(j); both=[x for x in sc if x in scope]; new=[x for x in sc if x not in scope]; pa=[scope.index(x) for x in both]; pb=[sc.index(x) for x in both]; pn=[sc.index(x) for x in new]; look={}
            for c,w in rs.items(): look.setdefault(tuple([c[i] for i in pb]),[]).append((tuple([c[i] for i in pn]),w))
            last=not rest; full=scope+tuple(new); out={}
            if last: cut=[i for i,x in enumerate(full) if x!=v]
            for c,w in rows.items():
                for add,w2 in look.get(tuple([c[i] for i in pa]),()):
                    k=c+add; x=K.times(w,w2)
                    if last: k=tuple([k[i] for i in cut]); x=K.plus(out[k],x) if k in out else x
                    out[k]=x
                if len(out)>s.LIMIT: raise TooBig(f'{len(out)} rows')
            scope,rows=(tuple(full[i] for i in cut),out) if last else (full,out)
            if last: return scope,rows
        cut=[i for i,x in enumerate(scope) if x!=v]; out={}
        for c,w in rows.items(): k=tuple([c[i] for i in cut]); out[k]=K.plus(out[k],w) if k in out else w
        return tuple(scope[i] for i in cut),out
    # ---- asking ----
    def pose(s,q):
        ch=q.get('change'); m=s.model; m.extra=(ch or {}).get('with',{}); need(m,q['ask'],ch); a=s.history(); b=s.history(ch) if ch else a
        told=[]; s.now=('told',0,0)
        for i,f in facts(m,q):
            need(m,f,None); told.append((i,s.op('not',[s.op('not',[s.say(f,a,a)])])))
        s.now=('asked',0,0); g=s.op('not',[s.op('not',[s.say(q['ask'],a,b)])]); return told,g
    def weigh(s,q,K=Could,weights=None,soft=None):
        """{True: w, False: w}. What is left about the question when everything else is forgotten. soft: id -> price for evidence that turns out wrong."""
        told,g=s.pose(q); held=[]
        for i,x in told:
            if soft and i in soft:
                if len(s.dom[x])>1: held.append((('soft',x,i,soft[i]),(x,),{(True,):None,(False,):soft[i]}))
                else: held.append((('soft',x,i,soft[i]),(),{():None if s.dom[x][0] else soft[i]}))
            else: held.append(s.held(x,True))
        for n,x in q.get('pin',{}).items(): held.append(s.held(s.leaf[n],x))
        keep=frozenset([g]) if len(s.dom[g])>1 else frozenset(); out={True:K.zero,False:K.zero}; total=K.one; rest={}
        for sc,rows in s.forget(held,keep,K,weights):
            if not sc: total=K.times(total,rows[()]) if rows else K.zero
            else:
                for x in(True,False): rest[x]=K.times(rest.get(x,K.one),rows.get((x,),K.zero))
        used=s.reach([i for _,sc,_ in held for i in sc]+list(keep)); ms=s.model.ranges(s.model.extra)
        for n in ms: # anything the question never touches still has its own alternatives
            i=s.leaf[n]
            if i not in used:
                t=K.zero
                for x in s.dom[i]: t=K.plus(t,((weights or {}).get(n) or {}).get(x,K.one))
                total=K.times(total,t)
        for x in(True,False): out[x]=K.times(total,rest.get(x,K.zero)) if keep else total if s.dom[g][0]==x else K.zero
        return out
    def answer(s,q,why=False):
        try: w=s.weigh(q)
        except Missing as x: return dict(answer='no rule',name=str(x))
        except Circular as x: return dict(answer='circular',name=str(x))
        except TooBig as x: return dict(answer='stopped',reason=str(x))
        return dict(answer='open' if w[True] and w[False] else 'must' if w[True] else 'ruled out' if w[False] else 'contradiction')
