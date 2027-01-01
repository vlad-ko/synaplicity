// Ordinary SQLite: stored evidence, and corrections as rows. Every method shares this file, so none gets a cheaper durable write.
import {DatabaseSync} from 'node:sqlite';
import {C,LATE,PROBE,lateRows,probed,summarise} from './model.mjs';
export function create(file,services,mixed,groups=summarise(services,mixed)) {
  const db=open(file);
  db.exec(`CREATE TABLE evidence(bucket INT,build INT,tenant INT,service INT,arrived INT,n INT,slow INT,PRIMARY KEY(bucket,build,tenant,service,arrived)) WITHOUT ROWID;
    CREATE INDEX by_service ON evidence(service,bucket,build,arrived,n,slow);
    CREATE TABLE correction(id TEXT,bucket INT,lo INT,hi INT,tenant INT,reach TEXT,known INT,restored INT,PRIMARY KEY(id,bucket)) WITHOUT ROWID;
    CREATE TABLE base(service INTEGER PRIMARY KEY,mask INT);
    CREATE TABLE meta(k TEXT PRIMARY KEY,v INT) WITHOUT ROWID;`);
  db.exec('BEGIN'); const put=db.prepare('INSERT INTO evidence VALUES(?,?,?,?,0,?,?)');
  for(let k=0;k<groups.n.length;k++) put.run(groups.bucket[k],groups.build[k],Math.floor(groups.service[k]/100),groups.service[k],groups.n[k],groups.slow[k]);
  db.exec(`INSERT INTO meta VALUES('services',${services}),('revision',0),('late',0)`); rebase(db,services); db.exec('COMMIT'); return db;
}
export function open(file) {const db=new DatabaseSync(file); db.exec('PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL; PRAGMA cache_size=-65536'); return db;}
// The uncorrected answer, stored once per service. Arriving evidence updates it. Corrections never do.
function rebase(db,services) {
  const m=new Uint16Array(services); for(let s=0;s<services;s++) if(probed(s)) m[s]=1<<PROBE;
  for(const r of db.prepare('SELECT service,bucket FROM evidence GROUP BY service,bucket HAVING sum(slow)*10>=sum(n)').iterate()) m[r.service]|=1<<r.bucket;
  const put=db.prepare('INSERT OR REPLACE INTO base VALUES(?,?)'); for(let s=0;s<services;s++) put.run(s,m[s]);
}
export const meta=(db,k)=>db.prepare('SELECT v FROM meta WHERE k=?').get(k).v;
function revise(db,to) {const v=to??meta(db,'revision')+1; db.prepare("UPDATE meta SET v=? WHERE k='revision'").run(v); return v;}
function commit(db,work) {db.exec('BEGIN IMMEDIATE'); try {const r=work(); db.exec('COMMIT'); return r;} catch(e) {db.exec('ROLLBACK'); throw e;}}
export function step(db,[what,id]) {
  return commit(db,()=>{
    if(what==='add') {const c=C[id],v=revise(db),q=db.prepare('INSERT OR REPLACE INTO correction VALUES(?,?,?,?,?,?,?,NULL)'); for(let b=c.b0;b<=c.b1;b++) q.run(id,b,c.lo,c.hi,c.tenant,c.reach,v);}
    else if(what==='drop') db.prepare('UPDATE correction SET restored=? WHERE id=? AND restored IS NULL').run(revise(db),id);
    else if(what==='late') {const n=meta(db,'services'),q=db.prepare('INSERT INTO evidence VALUES(?,?,?,?,?,?,?)'); revise(db,LATE); for(const r of lateRows(n)) q.run(r.bucket,r.build,Math.floor(r.service/100),r.service,LATE,r.n,r.slow); db.exec("UPDATE meta SET v=100 WHERE k='late'"); rebase(db,n);}
  });
}
export const active=(db,at)=>db.prepare('SELECT * FROM correction WHERE known<=? AND (restored IS NULL OR restored>?)').all(at,at);
