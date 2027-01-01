// Run on a fresh generator database with Node 24. No telemetry leaves the host.
import {DatabaseSync} from 'node:sqlite';
import {openHistory} from '../../src/sqlite.mjs';
import {prepareClaims} from '../../src/query.mjs';
import {existsSync,statSync} from 'node:fs';
import assert from 'node:assert/strict';
const file=process.argv[2], path=file+'.history', clock=()=>performance.now();
assert(!existsSync(path));
const sql=new DatabaseSync(file,{readOnly:true});
const services=sql.prepare('select count(*) n from probes').get().n;
const cases=[[1,0],[10,0],[100,0],[100,1]];
const windows=b=>[...(b<=5?[0]:[]),...(b>=4?[1]:[])];
function rec(id,kind,refs=[],data={},known=1){
 return {id,kind,known,refs,data:{by:'fixture',text:id,...data}};
}
const claim=(s,w)=>'c'+(2*s+w);
let t=clock();
const root=[];
for(let i=0;i<2*services;i++)root.push(rec('c'+i,'claim'));
for(const {service:s,positive} of sql.prepare('SELECT * FROM probes').iterate()){
 if(!positive)continue;
 root.push(rec('p'+s,'source'));
 for(const w of [0,1])root.push(rec('p'+s+'w'+w,'derived',['p'+s],{supports:claim(s,w)}));
}
for(let build=0;build<100;build++)for(let b=0;b<10;b++)root.push(rec('g'+build+'b'+b,'source'));
for(const {bucket:b,service:s,build} of sql.prepare('SELECT * FROM evidence WHERE slow*10>=n').iterate()){
 const src='s'+s+'b'+b,gate='g'+build+'b'+b;
 root.push(rec(src,'source'));
 for(const w of windows(b))root.push(rec(src+'w'+w,'derived',[src,gate],{supports:claim(s,w)}));
}
const makeMs=clock()-t,open=()=>openHistory(path,'storefront','tick');
t=clock();
let db=open();
const base=db.append({path:'main',parent:null,records:root}),pins=[];
for(const [limit,local] of cases){
 const branch='alt'+pins.length,ids=[];
 if(local){
  // Withhold an aggregate source in one tenant, without touching shared gates.
  for(const r of sql.prepare('SELECT * FROM evidence WHERE service<100 AND bucket IN (4,5) AND slow*10>=n').iterate())
    ids.push('s'+r.service+'b'+r.bucket);
 }else for(let build=0;build<limit;build++)for(const b of [4,5])ids.push('g'+build+'b'+b);
 const cut=db.append({path:branch,parent:base,records:ids.map((x,i)=>rec('w'+i,'source',[],{retracts:x},2))});
 const restored=db.append({path:branch,parent:cut,records:ids.map((_,i)=>rec('r'+i,'source',[],{retracts:'w'+i},3))});
 pins.push([cut,restored]);
}
db.close();const writeMs=clock()-t;
t=clock();db=open();const h=db.load();db.close();const reopenMs=clock()-t;
t=clock();const compare=prepareClaims(h.view(base),1);const prepareMs=clock()-t;
function engine(pin){
 const without=h.withdrawals(pin,3).filter(id=>!id.startsWith('w'));
 return compare({without}).rows.map(x=>[x.id,x.change,x.after.via.slice().sort()]);
}
// Same ordered output. SQL gets a covering set of prepared routes in memory.
t=clock();
const ref=new DatabaseSync(':memory:');
ref.exec('CREATE TABLE routes(c INT,id TEXT,b INT,build INT,PRIMARY KEY(c,id)) WITHOUT ROWID; BEGIN');
const put=ref.prepare('INSERT INTO routes VALUES(?,?,?,?)');
for(const {bucket:b,service:s,build} of sql.prepare('SELECT * FROM evidence WHERE slow>=n/10.0').iterate()){
 if(b<6)put.run(s*2,'s'+s+'b'+b+'w0',b,build);
 if(b>3)put.run(s*2+1,'s'+s+'b'+b+'w1',b,build);
}
for(const {service:s} of sql.prepare('SELECT service FROM probes WHERE positive=1').iterate())
 for(const w of [0,1])put.run(2*s+w,'p'+s+'w'+w,-1,-1);
ref.exec('COMMIT');
const q=ref.prepare(`SELECT c,count(*) AS n,
 group_concat(id, ',') FILTER (WHERE NOT (b BETWEEN 4 AND 5 AND build<? AND (?=0 OR c<200))) AS via
 FROM routes GROUP BY c ORDER BY c`);
function baseline(limit,local){
 return q.all(limit,local).map(({c,n,via})=>{
  const a=via?via.split(',').sort():[];
  return ['c'+c,!a.length?'lost':a.length<n?'fewer-routes':'unchanged',a];
 });
}
const sqlPrepMs=clock()-t,original=baseline(0,0);
assert.equal(original.length,services*2);
assert.deepEqual(engine(base),original);
const results=cases.map(([limit,local],i)=>{
 const rows=engine(pins[i][0]);
 assert.deepEqual(rows,baseline(limit,local));
 assert.deepEqual(engine(pins[i][1]),original);
 const counts={lost:0,'fewer-routes':0,unchanged:0};
 for(const [id,change] of rows){
  if(local&&Number(id.slice(1))>=200)assert.equal(change,'unchanged');
  counts[change]++;
 }
 return {limit,local,counts,syn:[],sql:[]};
});
for(let round=0;round<35;round++)for(let j=0;j<cases.length;j++){
 const i=(round+j)%cases.length;
 for(const name of round%2?['sql','syn']:["syn","sql"]){
  const start=clock(),out=name==='sql'?baseline(...cases[i]):engine(pins[i][0]),elapsed=clock()-start;
  assert.equal(out.length,services*2);
  if(round>=5)results[i][name].push(elapsed);
 }
}
// supplemental
// Index the invalidated routes, then read all surviving routes for those claims.
t=clock();
ref.exec('CREATE INDEX by_bucket ON routes(b,build,c)');
const sparse=ref.prepare(`WITH affected AS MATERIALIZED (
 SELECT DISTINCT c FROM routes INDEXED BY by_bucket
 WHERE b IN (4,5) AND build<?1 AND (?2=0 OR c<200)
)
SELECT c,count(*) AS n,
 group_concat(id, ',') FILTER (WHERE NOT (b BETWEEN 4 AND 5 AND build<?1)) AS via
 FROM affected CROSS JOIN routes USING(c) GROUP BY c ORDER BY c`);
const indexMs=clock()-t;
function changedSQL(limit,local){
 return sparse.all({'?1':limit,'?2':local}).map(({c,via})=>
  ['c'+c,via?'fewer-routes':'lost',via?via.split(',').sort():[]]);
}
const changed=rows=>rows.filter(row=>row[1]!=='unchanged');
const extra=['synFiltered','sqlSparse','encodeFull','encodeSparse'];
for(const [i,r] of results.entries()){
 const full=baseline(...cases[i]),delta=changed(full);
 assert.deepEqual(changedSQL(...cases[i]),delta);
 r.bytes=[Buffer.byteLength(JSON.stringify(full)),Buffer.byteLength(JSON.stringify(delta))];
 for(const key of extra)r[key]=[];
 const methods=[
  ()=>changed(engine(pins[i][0])),()=>changedSQL(...cases[i]),
  ()=>JSON.stringify(full),()=>JSON.stringify(delta)
 ];
 for(let round=0;round<35;round++)for(let j=0;j<4;j++){
  const k=(round+j)%4,start=clock(),out=methods[k](),elapsed=clock()-start;
  assert(out.length>0 || delta.length===0);
  if(round>=5)r[extra[k]].push(elapsed);
 }
}
for(const r of results)for(const key of ["syn","sql",...extra]){
 const a=[...r[key]].sort((a,b)=>a-b);
 r[key+'MedianMs']=(a[14]+a[15])/2;r[key+'P95Ms']=a[28];
}
console.log(JSON.stringify({node:process.version,services,baseRecords:root.length,historyBytes:statSync(path).size,
 indexMs,makeMs,writeMs,reopenMs,prepareMs,sqlPrepMs,combinedPeakKiB:process.resourceUsage().maxRSS,results},null,2));
ref.close();sql.close();
