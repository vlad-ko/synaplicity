"""python3 run.py <candidate> <folder with events.db and queries.json> <answers.json>      Reads nothing else. Each candidate runs in its own process.
candidates: reduced (the one submitted), memory, sqlite-build, sqlite, scan-arrays (the cheapest complete baseline), scan-plain"""
import json,os,resource,shutil,sqlite3,sys,time
resource.setrlimit(resource.RLIMIT_DATA,(2<<30,2<<30))
name,folder,answers=sys.argv[1:4]; db=folder+'/events.db'; side=answers+'.side.db'; t0=time.perf_counter(); stat=lambda:resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
if name=='sqlite-build': # a copy with two indexes, and the summary beside it
    shutil.copy(db,side); d=sqlite3.connect(side); d.execute('CREATE INDEX leaving ON events(tenant,a,id,known,audience,b)'); d.execute('CREATE INDEX entering ON events(tenant,b,id,known,audience,a)'); d.commit(); d.close()
    from select_evidence import Sqlite,Summary
    import pickle; S=Summary(Sqlite(side)); pickle.dump(S,open(side+'.summary','wb')); print(json.dumps(dict(candidate=name,setup_s=round(time.perf_counter()-t0,3),peak_mib=round(stat()),extra_bytes=os.path.getsize(side)-os.path.getsize(db)+os.path.getsize(side+'.summary'),conflict_records={t:len(c) for t,c in S.core.items()}))); sys.exit()
Q=json.load(open(folder+'/queries.json'))
if name=='memory':
    from select_evidence import Memory,Selector
    d=sqlite3.connect(f'file:{db}?mode=ro',uri=True); E=Selector(Memory(d.execute('SELECT id,tenant,known,audience,a,b FROM events'),d.execute('SELECT id,known,active FROM revisions ORDER BY known,rowid')))
elif name=='reduced':
    from select_evidence import reduced
    E,kept,read=reduced(sqlite3.connect(f'file:{db}?mode=ro',uri=True))
elif name=='sqlite':
    import pickle
    from select_evidence import Sqlite,Selector,Summary
    E=Selector(Sqlite(side),pickle.load(open(side+'.summary','rb')))
else: import baseline; E=(baseline.Arrays if name=='scan-arrays' else baseline.Plain)(db)
setup=time.perf_counter()-t0; out=[]; ms=[]; looked=[]; proof=[]
for q in Q:
    t=time.perf_counter(); r=E.ask(*q); ms.append(1000*(time.perf_counter()-t)); out.append(r[0]); looked.append(r[1] if isinstance(r[1],int) else len(r[2])); proof.append(None if isinstance(r[1],int) else len(r[1]))
total=time.perf_counter()-t0; json.dump(out,open(answers,'w')); o=sorted(ms); l=sorted(looked); print(json.dumps(dict(candidate=name,setup_s=round(setup,3),total_s=round(total,3),median_ms=round(o[50],3),p95_ms=round(o[94],3),worst_ms=round(o[-1],3),first_ms=round(ms[0],3),peak_mib=round(stat()),examined_median=l[50],examined_most=l[-1],proof_longest=max([p for p in proof if p is not None],default=None))))
