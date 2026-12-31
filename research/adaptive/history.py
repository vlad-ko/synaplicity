"""Five ways to keep a support graph whose sources are corrected and whose past must stay readable.
log       SQLite. Store only the correction. Work out a conclusion when asked, by walking back through what it rests on
status    SQLite. On each correction, also store every conclusion whose status changed, with the revision it changed at
lmdb      the same as status, in LMDB, an embedded key-value store that copies pages on write
bynode    the same table as status, read the other way round: fetch every status the record ever had, on any path, and keep the
          nearest one the pin can see. The list of visible paths is worked out once per pin and reused
pages     SQLite. Statuses packed into small pages under a tree. A correction copies the pages it touches and saves a new top, so
          every revision is a complete tree that shares unchanged pages. Forks need no lookup through ancestors
Every correction is one durable transaction. Reads happen after reopening. Forks inherit their parent up to the fork revision."""
import sys,os,json,time,sqlite3,struct,random,subprocess,tempfile,statistics as st
import lmdb
CASE,EV=100,30
def graph(n,hub,seed=1):
    """Groups of 100: 30 sources, 70 conclusions with one or two routes of two inputs. Node 0 is a source cited by `hub` conclusions."""
    g=random.Random(seed); routes=[]; total=1+n//CASE*CASE; conc=[i for i in range(1,total) if (i-1)%CASE>=EV]; hubbed=set(g.sample(conc,hub))
    for i in conc:
        b=1+(i-1)//CASE*CASE; k=(i-1)%CASE
        if i in hubbed: routes.append((i,(0,b+g.randrange(EV)))); continue
        for _ in range(g.choice((1,2))): routes.append((i,tuple({b+g.randrange(EV),b+g.randrange(k)})))
    return total,routes
class Paths:
    """Which revisions a path can see: its own, then its parent's up to the fork."""
    def __init__(s): s.p={0:None}
    def chain(s,path,top):
        while True:
            yield path,top
            if s.p[path] is None: return
            path,at=s.p[path]; top=min(top,at)
class Sql(Paths):
    def __init__(s,f,routes=None,status=False):
        super().__init__(); s.status=status; s.db=db=sqlite3.connect(f,isolation_level=None,timeout=60); db.executescript('PRAGMA journal_mode=WAL;PRAGMA synchronous=FULL;PRAGMA cache_size=-200000;')
        if routes:
            db.executescript('CREATE TABLE route(id INTEGER PRIMARY KEY,conc INT);CREATE TABLE input(route INT,src INT,PRIMARY KEY(route,src)) WITHOUT ROWID;CREATE TABLE state(node INT,path INT,rev INT,down INT,PRIMARY KEY(node,path,rev)) WITHOUT ROWID;CREATE TABLE fork(path INTEGER PRIMARY KEY,parent INT,at INT);'); db.execute('BEGIN')
            db.executemany('INSERT INTO route VALUES(?,?)',((i,c) for i,(c,_) in enumerate(routes))); db.executemany('INSERT INTO input VALUES(?,?)',((i,x) for i,(_,xs) in enumerate(routes) for x in xs)); [db.execute(x) for x in('CREATE INDEX by_src ON input(src,route)','CREATE INDEX by_conc ON route(conc,id)','COMMIT')]
        for a,b,c in db.execute('SELECT * FROM fork'): s.p[a]=(b,c)
    def fork(s,path,parent,at): s.db.execute('INSERT INTO fork VALUES(?,?,?)',(path,parent,at)); s.p[path]=(parent,at)
    def last(s,node,path,top):
        for p,t in s.chain(path,top):
            r=s.db.execute('SELECT down FROM state WHERE node=? AND path=? AND rev<=? ORDER BY rev DESC LIMIT 1',(node,p,t)).fetchone()
            if r: return r[0]
        return 0
    def routes_of(s,c): return [[x for (x,) in s.db.execute('SELECT src FROM input WHERE route=?',(r,))] for (r,) in s.db.execute('SELECT id FROM route WHERE conc=?',(c,)).fetchall()]
    def users(s,n): return [c for (c,) in s.db.execute('SELECT DISTINCT conc FROM input JOIN route ON id=route WHERE src=?',(n,))]
    def put(s,rows): s.db.executemany('INSERT OR REPLACE INTO state VALUES(?,?,?,?)',rows)
    def begin(s): s.db.execute('BEGIN IMMEDIATE')
    def commit(s): s.db.execute('COMMIT')
    def close(s): s.db.close()
class ByNode(Sql):
    def __init__(s,*a): super().__init__(*a); s.seen={}
    def visible(s,path,top):
        """path -> (how far up the chain, revision limit). Built once for the fork point and shared by later pins on the path."""
        if path not in s.seen: s.seen[path]={p:(i,t) for i,(p,t) in enumerate(s.chain(path,1<<60))}
        return s.seen[path]
    def last(s,node,path,top):
        see=s.visible(path,top); best=None
        for p,r,d in s.db.execute('SELECT path,rev,down FROM state WHERE node=?',(node,)):
            at=see.get(p)
            if at and r<=min(at[1],top) and (best is None or (-at[0],r)>best[0]): best=((-at[0],r),d)
        return best[1] if best else 0
class Pages(Sql):
    """Leaf: 512 statuses as bits. Branch: 32 child page numbers. Page 0 means nothing below is withdrawn. Three levels cover 16 million records."""
    LEAF,FAN,DEPTH=512,32,3
    def __init__(s,f,routes=None,status=True):
        super().__init__(f,routes,True)
        if routes: s.db.executescript('CREATE TABLE page(id INTEGER PRIMARY KEY,body BLOB);CREATE TABLE top(path INT,rev INT,page INT,PRIMARY KEY(path,rev)) WITHOUT ROWID;')
    def tree(s,path,top):
        for p,t in s.chain(path,top): # one step, unless the pin is earlier than the path's own start
            r=s.db.execute('SELECT page FROM top WHERE path=? AND rev<=? ORDER BY rev DESC LIMIT 1',(p,t)).fetchone()
            if r: return r[0]
        return 0
    def fork(s,path,parent,at): # the fork starts as a second name for the parent's tree
        s.begin(); s.db.execute('INSERT INTO fork VALUES(?,?,?)',(path,parent,at)); s.db.execute('INSERT INTO top VALUES(?,?,?)',(path,at,s.tree(parent,at))); s.commit(); s.p[path]=(parent,at)
    def begin(s): super().begin(); s.next=(s.db.execute('SELECT max(id) FROM page').fetchone()[0] or 0)+1 # another process may have added pages
    def body(s,p): return s.db.execute('SELECT body FROM page WHERE id=?',(p,)).fetchone()[0]
    def last(s,node,path,top):
        p=s.tree(path,top); leaf,bit=divmod(node,s.LEAF)
        for lvl in range(s.DEPTH-1,-1,-1):
            if not p: return 0
            i=leaf//s.FAN**lvl%s.FAN; p=struct.unpack_from('<Q',s.body(p),8*i)[0]
        return s.body(p)[bit>>3]>>(bit&7)&1 if p else 0
    def put(s,rows):
        rows=list(rows); path,rev=rows[0][1:3]; by={}
        for n,_,_,d in rows: by.setdefault(n//s.LEAF,[]).append((n%s.LEAF,d))
        out=[]
        def save(b): p=s.next; s.next+=1; out.append((p,bytes(b))); return p
        def go(p,lvl,leaves):
            if lvl<0:
                b=bytearray(s.body(p)) if p else bytearray(s.LEAF//8)
                for bit,d in by[leaves[0]]: b[bit>>3]=b[bit>>3]&~(1<<(bit&7))|d<<(bit&7)
                return save(b)
            b=bytearray(s.body(p)) if p else bytearray(8*s.FAN); group={}
            for l in leaves: group.setdefault(l//s.FAN**lvl%s.FAN,[]).append(l)
            for i,ls in group.items(): struct.pack_into('<Q',b,8*i,go(struct.unpack_from('<Q',b,8*i)[0],lvl-1,ls))
            return save(b)
        root=go(s.tree(path,rev-1),s.DEPTH-1,sorted(by)); s.db.executemany('INSERT INTO page VALUES(?,?)',out); s.db.execute('INSERT OR REPLACE INTO top VALUES(?,?,?)',(path,rev,root))
class Lm(Paths):
    status=True
    def __init__(s,f,routes=None,**_):
        super().__init__(); s.env=lmdb.open(f,map_size=8<<30,max_dbs=4,subdir=False); s.t=None; s.R,s.U,s.S,s.F=(s.env.open_db(x) for x in(b'r',b'u',b's',b'f'))
        if routes:
            r,u={},{}
            for c,xs in routes:
                r.setdefault(c,[]).append(xs)
                for x in xs: u.setdefault(x,set()).add(c)
            with s.env.begin(write=True) as t:
                for c in sorted(r): t.put(struct.pack('>I',c),json.dumps(r[c]).encode(),db=s.R,append=True)
                for x in sorted(u): t.put(struct.pack('>I',x),struct.pack(f'>{len(u[x])}I',*sorted(u[x])),db=s.U,append=True)
        s.t=s.env.begin()
        for k,v in s.t.cursor(db=s.F): s.p[struct.unpack('>I',k)[0]]=struct.unpack('>II',v)
    def fork(s,path,parent,at): s.begin(); s.t.put(struct.pack('>I',path),struct.pack('>II',parent,at),db=s.F); s.commit(); s.p[path]=(parent,at)
    def last(s,node,path,top):
        cur=s.t.cursor(db=s.S)
        for p,t in s.chain(path,top):
            want=struct.pack('>III',node,p,t); ok=cur.set_range(want)
            if not(ok and cur.key()==want): ok=cur.prev() if ok else cur.last()
            if ok and cur.key()[:8]==want[:8]: return cur.value()[0]
        return 0
    def routes_of(s,c): v=s.t.get(struct.pack('>I',c),db=s.R); return json.loads(v) if v else []
    def users(s,n): v=s.t.get(struct.pack('>I',n),db=s.U); return struct.unpack(f'>{len(v)//4}I',v) if v else ()
    def put(s,rows):
        for n,p,r,d in rows: s.t.put(struct.pack('>III',n,p,r),bytes([d]),db=s.S)
    def begin(s): s.t.abort(); s.t=s.env.begin(write=True)
    def commit(s): s.t.commit(); s.t=s.env.begin()
    def close(s): s.t.abort(); s.env.close()
def correct(d,src,path,rev,down):
    """Withdraw or restore one source. Returns how many conclusions changed. rev may be a function that picks the number once the write lock is held."""
    d.begin(); rev=rev(d) if callable(rev) else rev; new={src:down}; order=[src]
    if d.status: # inputs always have lower numbers than the conclusion, so settling in number order visits each once
        import heapq; heap=[]; queued=set()
        def push(n):
            for c in d.users(n):
                if c not in queued: queued.add(c); heapq.heappush(heap,c)
        push(src)
        while heap:
            c=heapq.heappop(heap); now=int(not any(all(not(new[x] if x in new else d.last(x,path,rev-1)) for x in xs) for xs in d.routes_of(c)))
            if now!=d.last(c,path,rev-1): new[c]=now; push(c)
    d.put((n,path,rev,x) for n,x in new.items()); d.commit(); return len(new)-1
def ask(d,node,path,rev):
    if d.status: return d.last(node,path,rev)
    memo={}
    def down(n):
        if n not in memo: rs=d.routes_of(n); memo[n]=d.last(n,path,rev) if not rs else int(not any(all(not down(x) for x in xs) for xs in rs))
        return memo[n]
    return down(node)
def plan(total,hist,forks,hot=0,seed=3):
    """A script of corrections: mostly narrow, one wide withdrawal and one wide restoration near the end, then forks off random past points."""
    g=random.Random(seed); state={}; out=[]; rev=0; srcs=lambda:1+g.randrange((total-1)//CASE)*CASE+g.randrange(EV)
    def step(path,s): nonlocal rev; rev+=1; d=1-state.get((path,s),0); state[path,s]=d; out.append(('set',s,path,rev,d))
    for i in range(hist): step(0,srcs())
    step(0,0); step(0,0)
    parent,at=0,rev
    for p in range(1,forks+1):
        at=hist+2 if hot==2 else g.randrange(max(1,at-5),at+1) if parent else g.randrange(1,at+1); parent=0 if hot==2 else parent; out.append(('fork',p,parent,at)); rev+=1; s=1 if hot else srcs(); down=p%2 if hot else 1; out.append(('set',s,p,rev,down)); parent,at=p,rev # each fork grows from the one before
    return out
def truth(total,routes,script,node_pins):
    """Replay the script from nothing for each question."""
    forks={0:None}; [forks.__setitem__(x[1],(x[2],x[3])) for x in script if x[0]=='fork']; by={}
    for c,xs in routes: by.setdefault(c,[]).append(xs)
    out=[]
    for n,p,r in node_pins:
        lim={}; q,t=p,r
        while q is not None: lim[q]=t; f=forks[q]; q,t=(f[0],min(t,f[1])) if f else (None,0)
        down={}
        for x in script: # nearest path wins, which is also the latest revision visible
            if x[0]=='set' and x[2] in lim and x[3]<=lim[x[2]]: down[x[1]]=x[4]
        for c in sorted(by): down[c]=int(not any(all(not down.get(x,0) for x in xs) for xs in by[c]))
        out.append(down.get(n,0))
    return out
LAYOUTS={'log':lambda f,r=None:Sql(f,r),'status':lambda f,r=None:Sql(f,r,True),'lmdb':lambda f,r=None:Lm(f,r),'bynode':lambda f,r=None:ByNode(f,r,True),'pages':lambda f,r=None:Pages(f,r)}
def run(kind,n,hub,hist,forks,check,hot=0):
    """hot 1: every fork corrects the same source, and the deep reads ask about what rests on it. hot 2: the same, with all forks side by side off the main line."""
    total,routes=graph(n,hub); script=plan(total,hist,forks,hot); mk=LAYOUTS[kind]
    with tempfile.TemporaryDirectory(dir='.') as d:
        f=os.path.join(d,'x'); size=lambda:sum(os.path.getsize(os.path.join(d,x)) if x!='x' or kind!='lmdb' else os.stat(os.path.join(d,x)).st_blocks*512 for x in os.listdir(d)); t=time.perf_counter(); D=mk(f,routes); setup=time.perf_counter()-t
        if kind!='lmdb': D.db.execute('PRAGMA wal_checkpoint(TRUNCATE)')
        base=size(); narrow=[]; wide=[]; changed=[]
        for x in script:
            if x[0]=='fork': D.fork(*x[1:]); continue
            t=time.perf_counter(); k=correct(D,*x[1:]); e=(time.perf_counter()-t)*1e3; (wide if x[1]==0 else narrow).append(e); changed.append(k)
        if kind!='lmdb': D.db.execute('PRAGMA wal_checkpoint(TRUNCATE)')
        grown=size()-base; D.close(); D=mk(f); g=random.Random(8); top=max(x[3] for x in script if x[0]=='set'); last=script[-1][2] if forks else 0
        pick=lambda:1+g.randrange((total-1)//CASE)*CASE+EV+g.randrange(CASE-EV); main=[(pick(),0,g.randrange(1,hist+3)) for _ in range(500)]; near=[c for c,xs in routes if 1 in xs]; deep=[(g.choice(near) if hot else pick(),last,top) for _ in range(500)]
        def times(q):
            o=[]
            for a in q: t=time.perf_counter(); ask(D,*a); o.append((time.perf_counter()-t)*1e6)
            return round(st.median(o),1),round(sorted(o)[int(.99*len(o))],1)
        r=dict(kind=kind,nodes=total,hub=hub,history=hist,forks=forks,hot=hot,setup_s=round(setup,2),base_mb=round(base/1e6,1),added_mb=round(grown/1e6,2),narrow_ms=round(st.median(narrow),2),wide_ms=[round(x,1) for x in wide],wide_changed=max(changed),read_us=times(main),deep_fork_read_us=times(deep) if forks else None)
        if check: old=[x for x in script if x[0]=='set' and x[2]]; q=main[:60]+(deep[:60]+[(pick(),*g.choice(old)[2:4]) for _ in range(200)] if forks else []); q+=[(c,0,hist+1) for c,xs in routes if 0 in xs][:20]; assert [ask(D,*a) for a in q]==truth(total,routes,script,q),'wrong answer'; r['checked']=len(q)
        D.close(); return r
if __name__=='__main__':
    if len(sys.argv)>1: a=sys.argv; print(json.dumps(run(a[1],*map(int,a[2:])))); sys.exit()
    jobs=[(1000,100,50,8,1),(1000,100,50,40,1,1),(1000,100,50,40,1,2)]+[(n,500,200,0,0) for n in(10000,100000,1000000)]+[(100000,h,200,0,0) for h in(50,5000,50000)]+[(100000,500,h,0,0) for h in(2000,)]+[(100000,500,200,f,0) for f in(8,64,512)]+[(100000,500,200,f,0,h) for f,h in((512,1),(2000,1),(5000,2))]
    for j in jobs:
        for k in('log','status','bynode','lmdb','pages'):
            try: p=subprocess.run([sys.executable,__file__,k,*map(str,j)],capture_output=True,text=True,timeout=240); print(p.stdout.strip() if p.returncode==0 else json.dumps(dict(kind=k,job=j,end=p.stderr[-200:])),flush=True)
            except subprocess.TimeoutExpired: print(json.dumps(dict(kind=k,job=j,end='timeout')),flush=True)
