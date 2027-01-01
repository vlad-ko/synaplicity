"""Synthetic spans reduced to four numeric fields plus a time bucket."""
import json, os, sqlite3, sys, time, resource
from pathlib import Path

path = Path(sys.argv[1])
services = int(sys.argv[2]) if len(sys.argv)>2 else 10000
if services not in (100, 1000, 10000) or path.exists():
    raise ValueError('Choose a new file and 100, 1000 or 10000 services')
db = sqlite3.connect(path)
db.execute('PRAGMA journal_mode=WAL')
db.execute('PRAGMA synchronous=FULL')
db.executescript("""
CREATE TABLE spans(bucket INTEGER, service INTEGER, seq INTEGER, build INTEGER, ms INTEGER);
CREATE TABLE evidence(bucket INTEGER, service INTEGER, build INTEGER, n INTEGER, slow INTEGER,
 PRIMARY KEY(bucket,service)) WITHOUT ROWID;
CREATE TABLE probes(service INTEGER PRIMARY KEY, positive INTEGER);
""")
db.executemany('INSERT INTO probes VALUES(?,?)',
               ((s,int((s//100+s%100)%4==0)) for s in range(services)))
db.commit()
reader = sqlite3.connect(path)
times = []
clock = time.monotonic
for b in range(10):
    reader.execute('BEGIN')
    before = reader.execute('SELECT count(*) FROM evidence').fetchone()[0]
    start = clock()
    db.execute("""WITH RECURSIVE ticks(i) AS
        (VALUES(0) UNION ALL SELECT i+1 FROM ticks WHERE i<999)
        INSERT INTO spans SELECT ?,service,i,service%100,
        CASE WHEN (i*37+service)%100 < CASE WHEN (service/100+service%100+?)%5=0 THEN 20 ELSE 2 END
        THEN 800+i%200 ELSE 50+i%70 END FROM probes CROSS JOIN ticks""",(b,b))
    db.commit()
    inserted = clock()
    # Rowid interval covers only this batch in a new, single-writer database.
    db.execute("""INSERT INTO evidence SELECT bucket,service,build,count(*),sum(ms>=500)
         FROM spans WHERE rowid>? GROUP BY service""",(b*services*1000,))
    db.commit()
    aggregated = clock()
    assert reader.execute('SELECT count(*) FROM evidence').fetchone()[0] == before == b*services
    reader.commit()
    assert reader.execute('SELECT count(*) FROM evidence').fetchone()[0] == before+services
    db.execute('PRAGMA wal_checkpoint(TRUNCATE)')
    times.append([inserted-start,aggregated-inserted,clock()-aggregated])
    print('Committed bucket', b, file=sys.stderr, flush=True)
reader.close()
start=clock()
db.execute('CREATE INDEX build_window ON evidence(build,bucket,service)')
db.execute('PRAGMA wal_checkpoint(TRUNCATE)')
index=clock()-start
count=db.execute('SELECT count(*) FROM spans').fetchone()[0]
assert count==services*10000
assert db.execute('SELECT count(*) FROM evidence WHERE n!=1000 OR slow NOT IN (20,200)').fetchone()[0]==0
db.close()
print(json.dumps(dict(services=services,raw_rows=count,db_bytes=os.stat(path).st_size,
    sqlite=sqlite3.sqlite_version,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    index_s=index,batches_insert_aggregate_check_s=times)))
