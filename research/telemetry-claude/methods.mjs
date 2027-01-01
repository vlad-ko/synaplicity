// Five ways to answer the same questions. full() gives every answer as two masks per service. sparse() gives only services that changed.
import {createRequire} from 'node:module';
import {BUCKETS,MASK,PROBE,WINDOWS,buildOf,probed} from './model.mjs';
import {active,meta} from './store.mjs';
const now=db=>meta(db,'revision');
const GONE=`gone AS MATERIALIZED (SELECT DISTINCT e.service,e.bucket,e.build,e.arrived FROM correction c CROSS JOIN evidence e
  ON e.bucket=c.bucket AND e.build>=c.lo AND e.build<c.hi AND (c.tenant IS NULL OR e.tenant=c.tenant) AND (c.reach='all' OR e.arrived<=c.known)
  WHERE c.known<=?1 AND (c.restored IS NULL OR c.restored>?1))`;
// 1. Recompute everything from stored counts, every time.
export function scan(db) {
  const services=meta(db,'services'), all=db.prepare('SELECT service,bucket FROM evidence WHERE arrived<=?1 GROUP BY service,bucket HAVING sum(slow)*10>=sum(n)');
  const left=db.prepare(`WITH ${GONE} SELECT e.service,e.bucket FROM evidence e LEFT JOIN gone g ON g.service=e.service AND g.bucket=e.bucket AND g.build=e.build AND g.arrived=e.arrived
    WHERE e.arrived<=?1 AND g.service IS NULL GROUP BY e.service,e.bucket HAVING sum(e.slow)*10>=sum(e.n)`);
  const masks=q=>{const m=new Uint16Array(services); for(let s=0;s<services;s++) if(probed(s)) m[s]=1<<PROBE; for(const r of q) m[r.service]|=1<<r.bucket; return m;};
  const full=(at=now(db))=>({before:masks(all.all(at)),after:masks(left.all(at))});
  return {full,sparse(at){const {before,after}=full(at),out=[]; for(let s=0;s<services;s++) if(before[s]!==after[s]) out.push(s,before[s],after[s]); return out;},step(){},bytes:0};
}
// 2. The strong SQL baseline. Indexes find what a correction touches, and everything else comes from the stored uncorrected answer.
export function indexed(db) {
  const diff=`WITH ${GONE}, spot AS MATERIALIZED (SELECT DISTINCT service,bucket FROM gone),
    now AS (SELECT s.service,s.bucket,sum(CASE WHEN g.service IS NULL THEN e.n ELSE 0 END) n,sum(CASE WHEN g.service IS NULL THEN e.slow ELSE 0 END) slow
      FROM spot s CROSS JOIN evidence e INDEXED BY by_service ON e.service=s.service AND e.bucket=s.bucket LEFT JOIN gone g ON g.service=e.service AND g.bucket=e.bucket AND g.build=e.build AND g.arrived=e.arrived GROUP BY s.service,s.bucket),
    diff AS MATERIALIZED (SELECT service,sum(1<<bucket) touched,sum(CASE WHEN n>0 AND slow*10>=n THEN 1<<bucket ELSE 0 END) hit FROM now GROUP BY service)`;
  const sparse=db.prepare(`${diff} SELECT b.service s,b.mask x,(b.mask&~d.touched)|d.hit y FROM diff d JOIN base b ON b.service=d.service WHERE y<>x ORDER BY s`), base=db.prepare('SELECT mask FROM base ORDER BY service'), services=meta(db,'services');
  const check=at=>{if(at<meta(db,'late')) throw Error('The stored answer is newer than this revision. Use scan.'); return at;};
  const few=(at=now(db))=>{const out=[]; for(const r of sparse.all(check(at))) out.push(r.s,r.x,r.y); return out;};
  const one=db.prepare(`SELECT b.mask x,(SELECT coalesce(sum(1<<bucket),0) FROM (SELECT e.bucket FROM evidence e WHERE e.service=?2 AND NOT EXISTS(SELECT 1 FROM correction c WHERE c.bucket=e.bucket AND e.build>=c.lo AND e.build<c.hi AND (c.tenant IS NULL OR e.tenant=c.tenant) AND (c.reach='all' OR e.arrived<=c.known) AND c.known<=?1 AND (c.restored IS NULL OR c.restored>?1)) GROUP BY e.bucket HAVING sum(e.slow)*10>=sum(e.n))) | (b.mask&1024) y FROM base b WHERE b.service=?2`);
  return {sparse:few,full(at){const before=new Uint16Array(services); let s=0; for(const r of base.iterate()) before[s++]=r.mask; const after=before.slice(),d=few(at); for(let k=0;k<d.length;k+=3) after[d[k]]=d[k+2]; return {before,after};},one:(s,at=now(db))=>one.get(at,s),step(){},bytes:0};
}
// 3 and 4. Keep counts and surviving routes in memory. A correction visits only the stored groups it covers, and a group covered twice stays out
// until both corrections are lifted. Same arrays for both languages.
function loaded(db,until=Infinity) {
  const services=meta(db,'services'), rows=db.prepare('SELECT * FROM evidence WHERE arrived<=? ORDER BY bucket,build,tenant,service,arrived').all(Math.min(until,2**40)), G=rows.length;
  const a={service:new Uint32Array(G),bucket:new Uint8Array(G),n:new Uint32Array(G),slow:new Uint32Array(G),cover:new Uint16Array(G),total:new Uint32Array(services*BUCKETS),bad:new Uint32Array(services*BUCKETS),before:new Uint16Array(services),after:null}, build=new Uint16Array(G), tenant=new Uint16Array(G), arrived=new Uint32Array(G), start=new Map();
  rows.forEach((r,g)=>{a.service[g]=r.service;a.bucket[g]=r.bucket;a.n[g]=r.n;a.slow[g]=r.slow;build[g]=r.build;tenant[g]=r.tenant;arrived[g]=r.arrived; const k=r.service*BUCKETS+r.bucket; a.total[k]+=r.n;a.bad[k]+=r.slow; const p=r.bucket*100+r.build; if(!start.has(p)) start.set(p,[g,g]); start.get(p)[1]=g+1;});
  for(let s=0;s<services;s++) {let m=probed(s)?1<<PROBE:0; for(let b=0;b<BUCKETS;b++) {const k=s*BUCKETS+b; if(a.total[k]&&a.bad[k]*10>=a.total[k]) m|=1<<b;} a.before[s]=m;}
  a.after=a.before.slice(); return {a,build,tenant,arrived,start,services,G};
}
function shiftJs(from,to,by,service,bucket,n,slow,cover,total,bad,after) {
  for(let g=from;g<to;g++) {
    const old=cover[g], next=cover[g]=old+by; if((old===0)===(next===0)) continue;
    const s=service[g],b=bucket[g],k=s*BUCKETS+b; if(next>0) {total[k]-=n[g];bad[k]-=slow[g];} else {total[k]+=n[g];bad[k]+=slow[g];}
    if(total[k]>0&&bad[k]*10>=total[k]) after[s]|=1<<b; else after[s]&=~(1<<b);
  }
}
function changesJs(x,y,out) {let k=0; for(let s=0;s<x.length;s++) if(x[s]!==y[s]) {out[k]=s;out[k+1]=x[s];out[k+2]=y[s];k+=3;} return k;}
function memory(db,shift,changes) {
  let m=loaded(db), on=new Map(), out=new Uint32Array(m.services*3);
  const move=(h,c,by)=>{ // c covers whole runs of stored groups, apart from the tenant and arrival tests
    const a=h.a, go=(x,y)=>shift(x,y,by,a.service,a.bucket,a.n,a.slow,a.cover,a.total,a.bad,a.after);
    for(let p=c.lo;p<c.hi;p++) {const r=h.start.get(c.bucket*100+p); if(!r) continue; if(c.tenant===null&&c.reach==='all') {go(r[0],r[1]);continue;}
      let from=-1; for(let g=r[0];g<=r[1];g++) {const yes=g<r[1]&&(c.tenant===null||h.tenant[g]===c.tenant)&&(c.reach==='all'||h.arrived[g]<=c.known); if(yes&&from<0) from=g; if(!yes&&from>=0) {go(from,g);from=-1;}}}
  };
  const key=c=>c.id+'/'+c.bucket+'/'+c.known, sync=()=>{const want=new Map(active(db,now(db)).map(c=>[key(c),c])); for(const [k,c] of on) if(!want.has(k)) move(m,c,-1); for(const [k,c] of want) if(!on.has(k)) move(m,c,1); on=want;};
  sync();
  const past=at=>{const h=loaded(db,at); for(const c of active(db,at)) move(h,c,1); return h;}; // an old revision is rebuilt. Only the present is kept warm.
  const pick=at=>at===undefined||at===now(db)?m:past(at);
  return {full(at){const {a}=pick(at); return {before:a.before.slice(),after:a.after.slice()};},sparse(at){const {a}=pick(at); return Array.from(out.subarray(0,changes(a.before,a.after,out)));},one:(s)=>({x:m.a.before[s],y:m.a.after[s]}),
    step([what]){if(what==='late') {m=loaded(db);on=new Map();} sync();},get bytes(){return [...Object.values(m.a),m.build,m.tenant,m.arrived].reduce((t,x)=>t+x.byteLength,0);}};
}
export const js=db=>memory(db,shiftJs,changesJs);
export const native=()=>createRequire(import.meta.url)('./core.node');
export const rust=db=>{const c=native(); return memory(db,c.shift,c.changes);};
// 5. A tempting shortcut that is wrong: label each service with one build, and drop its whole bucket when that build is withdrawn.
export function shortcut(db) {
  const services=meta(db,'services'), base=Uint16Array.from(db.prepare('SELECT mask FROM base ORDER BY service').all(),r=>r.mask);
  const full=(at=now(db))=>{const after=base.slice(); for(const c of active(db,at)) for(let s=0;s<services;s++) if(buildOf(s)>=c.lo&&buildOf(s)<c.hi&&(c.tenant===null||Math.floor(s/100)===c.tenant)) after[s]&=~(1<<c.bucket); return {before:base,after};};
  return {full,sparse(at){const {before,after}=full(at),out=[]; for(let s=0;s<services;s++) if(before[s]!==after[s]) out.push(s,before[s],after[s]); return out;},step(){},bytes:0};
}
export const METHODS={scan,indexed,js,rust,shortcut};
export {MASK,WINDOWS};
