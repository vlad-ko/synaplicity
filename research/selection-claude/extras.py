"""S4 to S7, and growth. python3 extras.py <folder> <out.json>"""
import collections,json,os,random,sqlite3,sys,time
here=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[here+'/../scale',here+'/../planner',here+'/../common']
from select_evidence import Memory,Sqlite,Selector,Summary,reduced,target_only
import baseline
folder,dest=sys.argv[1:3]; Q=json.load(open(folder+'/queries.json')); d=sqlite3.connect(f'file:{folder}/events.db?mode=ro',uri=True); E,kept,read=reduced(d); A=[E.ask(*q) for q in Q]; full=baseline.Arrays(folder+'/events.db'); truth=[full.ask(*q)[0] for q in Q]; out=dict(records=read,records_that_could_ever_matter=kept,selector_matches_scan=[a[0] for a in A]==truth)
def db(rows,revs):
    x=sqlite3.connect(':memory:'); x.execute('CREATE TABLE events(id INTEGER PRIMARY KEY,tenant INT,day INT,known INT,audience INT,a INT,b INT)'); x.execute('CREATE TABLE revisions(id INT,known INT,active INT)'); x.executemany('INSERT INTO events VALUES(?,?,?,?,?,?,?)',rows); x.executemany('INSERT INTO revisions VALUES(?,?,?)',revs); return x
out['S4 following only the target']=dict(wrong=sum(target_only(E,*q)!=t for q,t in zip(Q,truth)),of=len(Q))
# S5: hand the selected records to the general engine
from loaded import Loaded
def engine(q,looked):
    rows=[r for r in looked.values() if E.visible(r,q[1],q[2])]; names={f'p{x}':'bool' for r in rows for x in r[3:5] if x}; names[f'p{q[3]}']='bool'; lit=lambda a,b:['or',*([['not',f'p{a}']] if a else []),*([f'p{b}'] if b else [])]; m=dict(steps=0,unknowns=names,rules={},evidence={f'e{r[0]}':dict(says=lit(r[3],r[4])) for r in rows}); a=Loaded(m).ask(dict(ask=f'p{q[3]}',evidence=list(m['evidence']))); return 'conflict' if a=='contradiction' else a
t=time.perf_counter(); got=[engine(q,a[2]) for q,a in zip(Q,A)]; out['S5 the general engine on the selected records']=dict(differs=sum(x!=y for x,y in zip(got,truth)),ms_per_question=round(10*(time.perf_counter()-t),2)); short=[engine(q,{r[0]:r for r in a[1]}) for q,a in zip(Q,A) if a[1]]; out['the proof alone gives the same answer']=f"{sum(x==a[0] for x,a in zip(short,[a for a in A if a[1]]))} of {len(short)}"
# S6: a year of one tenant's records cannot be read. The summary, and a note of which records could join a conflict, were kept from before.
rows=d.execute('SELECT * FROM events').fetchall(); revs=d.execute('SELECT * FROM revisions ORDER BY known,rowid').fetchall(); by=collections.defaultdict(list); [by[r[1]].append(r) for r in rows]; C=collections.Counter(); lies=quiet=0
for year in range(5):
    lost=lambda k:year*365<=k<(year+1)*365
    for t,rs in by.items():
        part=Selector(Memory([(i,t,k,w,a,b) for i,_,_,k,w,a,b in rs if not lost(k)],revs),E.sum); core=[r for r in E.sum.core[t] if not lost(r[1])]; whole=E.sum.core[t]; gone=len(core)<len(whole); E.sum.core[t]=core
        for q,tr in zip(Q,truth):
            if q[0]!=t: continue
            a,_,_=part.ask(*q); day=q[1]; touched=year*365<=day
            # what could the missing records still change? They can only add, since withdrawals are kept apart.
            safe=not touched or a=='conflict' or not gone and (a!='open' or q[3] not in E.sum.true[t] and q[3] not in E.sum.doomed[t]); quiet+=a!=tr
            if safe: C['answered']+=1; lies+=a!=tr
            else: C['answer withheld']+=1; C['withheld, though it was right']+=a==tr
        E.sum.core[t]=whole
out['S6 a year is missing']=dict(C,wrong_answers_given=lies,wrong_if_we_had_not_noticed=quiet)
# S7
side=dest+'.side.db'; x=sqlite3.connect(side); d.backup(x); x.execute('CREATE INDEX IF NOT EXISTS leaving ON events(tenant,a)'); x.execute('CREATE INDEX IF NOT EXISTS entering ON events(tenant,b)'); x.commit(); x.close(); B=Selector(Sqlite(side)); b=[B.ask(*q) for q in Q]; out['S7 two stores']=dict(answers_differ=sum(x[0]!=y[0] for x,y in zip(A,b)),records_examined_differ=sum(set(x[2])!=set(y[2]) for x,y in zip(A,b))); os.remove(side)
# small random cases against a separate, obvious solver
def brute(rows,revs,q,n):
    day,who,target=q; on={i:1 for i,*_ in rows}
    for i,k,a in sorted(revs,key=lambda r:r[1]):
        if k<=day: on[i]=a
    vis=[(a,b) for i,t,k,w,a,b in rows if k<=day and w in(0,who) and on[i]]; fits=[w for w in range(1<<n) if all((a and not w>>(a-1)&1) or (b and w>>(b-1)&1) for a,b in vis)]; s={w>>(target-1)&1 for w in fits}; return 'conflict' if not s else 'open' if len(s)==2 else 'must' if 1 in s else 'ruled out'
r=random.Random(9); n=bad=0; M=collections.Counter()
for _ in range(400):
    k=6; rows=[(i,0,r.randint(0,9),r.choice([0,0,1,2]),*r.choice([(0,r.randint(1,k)),(r.randint(1,k),0),*[(x,y) for x,y in [r.sample(range(1,k+1),2)]]*3])) for i in range(r.randint(3,12))]; rev=[(i,i*0+kk,i%2^j) for i in r.sample(range(len(rows)),2) for j,kk in enumerate(sorted(r.sample(range(10),2)))]; S=Selector(Memory(rows,rev)); x=db([(i,t,0,kn,w,a,b) for i,t,kn,w,a,b in rows],rev); S2,_,_=reduced(x)
    for _ in range(6): q=(r.randint(0,9),r.choice([1,2]),r.randint(1,k)); w=brute(rows,rev,q,k); M[w]+=1; n+=1; bad+=S.ask(0,*q)[0]!=w or S2.ask(0,*q)[0]!=w
out['small cases against every assignment']=dict(questions=n,wrong=bad,mix=dict(M)); json.dump(out,open(dest,'w'),indent=1); print(json.dumps(out,indent=1))
