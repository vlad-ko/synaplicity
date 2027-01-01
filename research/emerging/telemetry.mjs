// The #53 workload with two builds per service, answered three ways. Every way saves the same thing in one transaction: the correction or
// late readings, and a row for each service whose routes changed. Those rows make every past answer readable without any index.
//   sql       finds the touched buckets through per-build indexes, those below the threshold included, and recounts them
//   watch     the general index in watch.mjs, which holds every rule in memory
//   support   the same index, built only from what supports a conclusion today. Kept as the control that should fail
import {BUCKETS,MASK,PROBE,probed} from '../telemetry-claude/model.mjs'; import {meta} from '../telemetry-claude/store.mjs'; import {Watch,supportOnly} from './watch.mjs';
export function prepare(db) { // once per store: the answer table, filled with the uncorrected answers as revision 0
  db.exec(`CREATE TABLE answer(service INT,rev INT,mask INT,PRIMARY KEY(service,rev)) WITHOUT ROWID; CREATE INDEX answer_rev ON answer(rev); INSERT INTO answer SELECT service,0,mask FROM base; CREATE TABLE scope(id TEXT,bucket INT,lo INT,hi INT,tenant INT,seen INT,known INT,restored INT,PRIMARY KEY(id,bucket)) WITHOUT ROWID; ${process.env.FROZEN==='1'?'':'CREATE INDEX scope_live ON scope(bucket,lo,hi,tenant,seen,known) WHERE restored IS NULL;'} ANALYZE;`); // the index was added after the frozen run, which scanned lifted corrections. FROZEN=1 repeats that run
}
function log(db) { // the durable facts, shared by all methods
  const rev=db.prepare("UPDATE meta SET v=v+1 WHERE k='revision' RETURNING v"), put=db.prepare('INSERT INTO scope VALUES(?,?,?,?,?,?,?,NULL)'), lift=db.prepare('UPDATE scope SET restored=? WHERE id=? AND restored IS NULL'), rows=db.prepare('SELECT * FROM scope WHERE id=? AND restored=?'), live=db.prepare('SELECT * FROM scope WHERE restored IS NULL'), add=db.prepare('INSERT INTO evidence VALUES(?,?,?,?,?,?,?)'), old=db.prepare('SELECT mask FROM answer WHERE service=? ORDER BY rev DESC LIMIT 1'), save=db.prepare('INSERT INTO answer VALUES(?,?,?)');
  return {rev:()=>rev.get().v,live:()=>live.all(),
    record(e,v) {if(e.what==='add') {const out=[]; for(let b=e.b0;b<=e.b1;b++) {const s={id:e.id,bucket:b,lo:e.lo,hi:e.hi,tenant:e.tenant??null,seen:e.reach==='seen'?1:0,known:v}; put.run(s.id,b,s.lo,s.hi,s.tenant,s.seen,v);out.push(s);} return out;}
      if(e.what==='drop') {lift.run(v,e.id);return rows.all(e.id,v);} for(const r of e.rows) add.run(r.bucket,r.build,Math.floor(r.service/100),r.service,v,r.n,r.slow); return [];},
    was:s=>old.get(s).mask,save:(s,v,m)=>save.run(s,v,m)};
}
const tx=(db,f)=>{db.exec('BEGIN IMMEDIATE'); try {const r=f(); db.exec('COMMIT'); return r;} catch(e) {db.exec('ROLLBACK'); throw e;}};
// Turn touched buckets into saved changes. touched: Map service -> [bits looked at, bits that hold now]
function settle(l,v,touched) {const out=[]; for(const [s,[look,hold]] of touched) {const x=l.was(s), y=x&~look|hold; if(x!==y) {l.save(s,v,y); out.push(s,x,y);}} return out;}
const COVERED=`EXISTS(SELECT 1 FROM scope c WHERE c.restored IS NULL AND c.bucket=e.bucket AND e.build>=c.lo AND e.build<c.hi AND (c.tenant IS NULL OR c.tenant=e.tenant) AND (c.seen=0 OR e.arrived<=c.known))`;
export function sql(db) {
  const l=log(db), count=`SELECT s.service,sum(1<<s.bucket) look,sum(CASE WHEN n>0 AND slow*10>=n THEN 1<<s.bucket ELSE 0 END) hold FROM (SELECT s.service,s.bucket,sum(CASE WHEN ${COVERED} THEN 0 ELSE e.n END) n,sum(CASE WHEN ${COVERED} THEN 0 ELSE e.slow END) slow FROM spot s CROSS JOIN evidence e INDEXED BY by_service ON e.service=s.service AND e.bucket=s.bucket GROUP BY s.service,s.bucket) s GROUP BY s.service`;
  const some=db.prepare(`WITH spot AS MATERIALIZED (SELECT DISTINCT e.service,e.bucket FROM evidence e WHERE e.bucket BETWEEN ?1 AND ?2 AND e.build>=?3 AND e.build<?4 AND (?5 IS NULL OR e.tenant=?5)) ${count}`);
  const late=db.prepare(`WITH spot AS MATERIALIZED (SELECT DISTINCT value->>0 service,value->>1 bucket FROM json_each(?)) ${count}`);
  return {bytes:0,step:e=>tx(db,()=>{const v=l.rev(), c=l.record(e,v), rows=e.what==='late'?late.all(JSON.stringify(e.rows.map(r=>[r.service,r.bucket]))):some.all(Math.min(...c.map(x=>x.bucket)),Math.max(...c.map(x=>x.bucket)),c[0].lo,c[0].hi,c[0].tenant); return settle(l,v,new Map(rows.map(r=>[r.service,[r.look,r.hold]])));})};
}
export function graph(db) { // evidence -> one share rule per service and bucket, holding or not -> two claims per service
  const rows=db.prepare('SELECT * FROM evidence ORDER BY bucket,build,tenant,service,arrived').all(), services=meta(db,'services'), nodes=rows.map(r=>({input:true,hit:r.slow,n:r.n})), feed=Array.from({length:services*BUCKETS},()=>[]); rows.forEach((r,j)=>feed[r.service*BUCKETS+r.bucket].push(j));
  const probe=new Map(); for(let s=0;s<services;s++) if(probed(s)) {probe.set(s,nodes.length);nodes.push({input:true});} const first=nodes.length; for(const of of feed) nodes.push({rule:'share',of,min:[1,10]});
  for(let s=0;s<services;s++) for(const [a,b] of [[0,5],[4,9]]) {const of=[]; if(probe.has(s)) of.push(probe.get(s)); for(let k=a;k<=b;k++) of.push(first+s*BUCKETS+k); nodes.push({rule:'any',of});} return {rows,nodes,first,services};
}
export function watch(db,half=false) {
  const l=log(db); let {rows,nodes,first,services}=graph(db), kept; if(half) {const x=supportOnly(nodes); nodes=x.nodes; kept=x.kept;}
  const w=new Watch(nodes), num=j=>half?kept.get(j):j, back=half?new Map([...kept].map(([a,b])=>[b,a])):null, top=first+services*BUCKETS, where=new Map(), place=(r,j)=>{const k=r.bucket*100+r.build; if(!where.has(k)) where.set(k,[]); if(j!==undefined) where.get(k).push([j,r.tenant,r.arrived]);}; rows.forEach((r,j)=>place(r,num(j)));
  const pick=(c,out=[])=>{for(const x of c) for(let p=x.lo;p<x.hi;p++) for(const [j,t,a] of where.get(x.bucket*100+p)??[]) if((x.tenant===null||t===x.tenant)&&(!x.seen||a<=x.known)) out.push(j); return out;};
  const read=report=>{const t=new Map(); for(let k=0;k<report.length;k+=2) {const i=half?back.get(report[k]):report[k]; if(i<first||i>=top) continue; const s=Math.floor((i-first)/BUCKETS), b=(i-first)%BUCKETS, x=t.get(s)??[0,0]; x[0]|=1<<b; if(w.on[report[k]]) x[1]|=1<<b; t.set(s,x);} return t;};
  const open=l.live(); if(open.length) w.move(pick(open),1);
  return {get bytes(){return w.bytes;},rules:w.nodes.filter(x=>!x.input).length,links:w.to.length,w,step:e=>{let moved=[],by=0; try {return tx(db,()=>{const v=l.rev(), c=l.record(e,v); let r;
    if(e.what==='late') {const live=l.live(), base=w.nodes.length, rs=e.rows.map(x=>({...x,tenant:Math.floor(x.service/100),arrived:v})), list=rs.map(x=>{const rule=first+x.service*BUCKETS+x.bucket, f=num(rule); return {node:{input:true,hit:x.slow,n:x.n},feeds:f===undefined?[]:[f],covered:live.filter(q=>q.bucket===x.bucket&&x.build>=q.lo&&x.build<q.hi&&(q.tenant===null||q.tenant===x.tenant)&&!q.seen).length};}); r=w.arrive(list); rs.forEach((x,k)=>place(x,base+k));}
    else {moved=pick(c); by=e.what==='add'?1:-1; r=w.move(moved,by);} return settle(l,v,read(r));});} catch(x) {if(by) w.move(moved,-by); throw x;}}};
}
export const METHODS={sql,watch:db=>watch(db),support:db=>watch(db,true)};
// Reading the past. None of these needs an index in memory.
export function past(db) {const one=db.prepare('SELECT mask FROM answer WHERE service=? AND rev<=? ORDER BY rev DESC LIMIT 1'), all=db.prepare('SELECT (SELECT mask FROM answer a WHERE a.service=b.service AND a.rev<=?1 ORDER BY rev DESC LIMIT 1) m FROM base b ORDER BY b.service'), diff=db.prepare('SELECT service,mask,(SELECT mask FROM answer o WHERE o.service=a.service AND o.rev<a.rev ORDER BY rev DESC LIMIT 1) was FROM answer a WHERE rev=? ORDER BY service');
  return {one:(s,v)=>one.get(s,v).mask,all:v=>Uint16Array.from(all.all(v),r=>r.m),changes:v=>diff.all(v).flatMap(r=>[r.service,r.was,r.mask])};}
