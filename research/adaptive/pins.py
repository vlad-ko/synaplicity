"""Codex's proposed counterexample from #46: many single-record reads at old pins on deep forks, after sparse corrections.
recursive  SQLite. One recursive query climbs the fork chain and takes the nearest status
bynode     SQLite. Fetch the record's own statuses, keep the nearest one the pin can see
pages      SQLite. Every revision has its own complete tree of small pages, shared where unchanged
memory     Load every status once and keep an ancestor index over revisions that grows as corrections arrive
Each runs in a fresh process: open, first read, more reads, then new corrections with the index kept current."""
import sys,os,json,time,random,subprocess,tempfile,sqlite3,statistics as st
from history import LAYOUTS,graph,plan,correct,ask,truth,CASE,EV
T=time.perf_counter; KINDS=('recursive','bynode','pages','memory')
class Memory:
    """rows: record -> [(revision,status)]. An entry is visible from a pin when it is one of the pin's ancestors. Jump links test that in logarithmic time and are never renumbered."""
    def __init__(s,db):
        s.up={0:0}; s.jump={0:0}; s.deep={0:0}; s.rows={}; s.on={}; s.fork={a:(b,c) for a,b,c in db.execute('SELECT * FROM fork')}; s.tip={}
        for path,rev in db.execute('SELECT DISTINCT path,rev FROM state ORDER BY rev'): s.commit(path,rev)
        for n,r,d in db.execute('SELECT node,rev,down FROM state ORDER BY rev'): s.rows.setdefault(n,[]).append((r,d))
    def at(s,path,rev): # newest correction on this path at or before rev
        import bisect
        while True:
            l=s.on.get(path,[]); i=bisect.bisect_right(l,rev)
            if i: return l[i-1]
            if path not in s.fork: return 0
            path,f=s.fork[path]; rev=min(rev,f)
    def commit(s,path,rev):
        p=s.at(path,rev); s.up[rev]=p; s.deep[rev]=s.deep[p]+1; j=s.jump[p]; s.jump[rev]=s.jump[j] if s.deep[p]-s.deep[j]==s.deep[j]-s.deep[s.jump[j]] else p; s.on.setdefault(path,[]).append(rev)
    def last(s,n,path,rev):
        l=s.rows.get(n)
        if not l: return 0
        x=s.at(path,rev)
        for r,d in reversed(l):
            if r>x: continue
            while s.deep[x]>s.deep[r]: x=s.jump[x] if s.deep[s.jump[x]]>=s.deep[r] else s.up[x]
            if x==r: return d
        return 0
CLIMB='''WITH RECURSIVE see(path,top,i) AS (SELECT ?1,?2,0 UNION ALL SELECT parent,min(top,at),i+1 FROM see JOIN fork USING(path))
SELECT (SELECT down FROM state WHERE node=?3 AND state.path=see.path AND rev<=top ORDER BY rev DESC LIMIT 1) d FROM see WHERE d IS NOT NULL ORDER BY i LIMIT 1'''
def child(kind,f,job):
    total,qs,later=job; t=T(); D=LAYOUTS['pages' if kind=='pages' else 'bynode'](f)
    if kind=='memory': M=Memory(D.db); read=M.last
    elif kind=='recursive': read=lambda n,p,r:(D.db.execute(CLIMB,(p,r,n)).fetchone() or (0,))[0]
    else: read=D.last
    opened=T()-t; t=T(); ans=[read(*qs[0])]; first=T()-t; each=[]
    for q in qs[1:]: t=T(); ans.append(read(*q)); each.append((T()-t)*1e6)
    rss=int(next(l for l in open('/proc/self/status') if l.startswith('VmHWM')).split()[1])/1024; keep=[]
    if kind!='recursive': # bynode writes the same table, so its figure stands for recursive
        for x in later:
            t=T()
            if kind=='memory': # the durable write still happens; only the extra index work is timed
                correct(D,*x[1:]); rows=D.db.execute('SELECT node,down FROM state WHERE rev=? AND node IN (SELECT node FROM state WHERE path=? AND rev=?)',(x[3],x[2],x[3])).fetchall(); t=T(); M.commit(x[2],x[3]); [M.rows.setdefault(n,[]).append((x[3],d)) for n,d in rows]
            else: correct(D,*x[1:])
            keep.append((T()-t)*1e3)
        if kind=='memory': p,r=later[-1][2:4]; assert all(M.last(n,p,r)==D.last(n,p,r) for n in range(1,total,37)) # still right after the updates
    e=sorted(each); print(json.dumps(dict(open_ms=round(opened*1e3,1),first_read_ms=round(first*1e3,2),read_us=round(st.median(e),1),p99_us=round(e[int(.99*len(e))],1),keep_ms=round(st.median(keep),3) if keep else None,peak_mb=round(rss),answers=ans)))
def run(depth,n=100000,hist=200,check=False):
    total,routes=graph(n,500 if n>5000 else 100); script=plan(total,hist,depth); sets=[x for x in script if x[0]=='set']; g=random.Random(12); at=max(x[3] for x in sets); tip=sets[-1][2]
    touched=[c for c,xs in routes if any(x in {s[1] for s in sets[-depth:]} for x in xs)]
    old=[x for x in sets if x[2]]; pick=lambda:g.choice(touched) if g.random()<.5 else 1+g.randrange((total-1)//CASE)*CASE+EV+g.randrange(CASE-EV)
    qs=[(pick(),*g.choice(old)[2:4]) for _ in range(3000)]; later=[('set',1+g.randrange((total-1)//CASE)*CASE+g.randrange(EV),tip,at+1+i,1) for i in range(100)]; res=[]
    with tempfile.TemporaryDirectory(dir='.') as d:
        size={}
        for k in('bynode','pages'):
            f=os.path.join(d,k); D=LAYOUTS[k](f,routes); D.db.execute('PRAGMA wal_checkpoint(TRUNCATE)'); a=os.path.getsize(f)
            for x in script: D.fork(*x[1:]) if x[0]=='fork' else correct(D,*x[1:])
            D.db.execute('PRAGMA wal_checkpoint(TRUNCATE)'); D.close(); size[k]=os.path.getsize(f)-a
        for k in KINDS:
            b='pages' if k=='pages' else 'bynode'; f=os.path.join(d,'copy'); open(f,'wb').write(open(os.path.join(d,b),'rb').read()); [os.path.exists(f+x) and os.remove(f+x) for x in('-wal','-shm')]; json.dump((total,qs,later),open(os.path.join(d,'job'),'w'))
            p=subprocess.run([sys.executable,__file__,'child',k,f,os.path.join(d,'job')],capture_output=True,text=True); assert p.returncode==0,p.stderr[-500:]; r=json.loads(p.stdout); res.append((k,r)); a=r.pop('answers'); assert a==res[0][1].setdefault('_',a),k+' disagrees'
            r['added_mb']=round(size[b]/1e6,2)
        if check: assert res[0][1]['_'][:200]==truth(total,routes,script,qs[:200])
        res[0][1].pop('_')
    return [dict(depth=depth,records=total,method=k,**r,**({'checked':200} if check else {})) for k,r in res]
if __name__=='__main__':
    if sys.argv[1:2]==['child']: child(sys.argv[2],sys.argv[3],json.load(open(sys.argv[4]))); sys.exit()
    for a in((60,1000,50,True),(8,),(64,),(512,),(2000,)):
        for r in run(*a): print(json.dumps(r),flush=True)
