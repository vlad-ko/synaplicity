// Random histories: overlapping and tenant-local corrections, restorations, late readings that corrections may or may not cover, and reopening.
// Every revision, past ones included, must match replay.py, which works from single readings.   node verify.mjs [histories]
import {spawnSync} from 'node:child_process'; import {mkdtempSync,rmSync} from 'node:fs'; import {tmpdir} from 'node:os'; import {join} from 'node:path'; import assert from 'node:assert/strict';
import {create,open} from '../telemetry-claude/store.mjs'; import {METHODS,past,prepare} from './telemetry.mjs';
const runs=+(process.argv[2]??12), dir=mkdtempSync(join(tmpdir(),'e')); let checked=0,up=0,down=0,blind=0,steps=0;
function rng(seed) {let x=seed*7919+13>>>0; return n=>{x=Math.imul(x^x>>>15,2246822519)+0x9e3779b9>>>0; const y=Math.imul(x^x>>>13,3266489917)>>>0; return ((y^y>>>16)>>>0)%n;};}
const group=list=>{const m=new Map(); for(const [s,b,p,ms] of list) {const k=s+','+b+','+p, g=m.get(k)??{service:s,bucket:b,build:p,n:0,slow:0}; g.n++; if(ms>=500) g.slow++; m.set(k,g);} return [...m.values()];};
for(let seed=1;seed<=runs;seed++) {
  const r=rng(seed), services=120, readings=[], events=[], open_=[], make=(s,b,p,n,odds,v)=>{const out=[]; for(let i=0;i<n;i++) out.push([s,b,p,r(100)<odds?900:60,v]); readings.push(...out); return out;};
  for(let s=0;s<services;s++) for(let b=0;b<10;b++) for(let k=0;k<2+r(2);k++) make(s,b,r(12),3+r(12),[0,0,10,25][r(4)],0); // near the 10% line on purpose, with exact ties
  const first=group(readings), g={service:[],bucket:[],build:[],n:[],slow:[]}; for(const x of first) for(const k in g) g[k].push(x[k]);
  for(let v=1;v<=30;v++) {const a=r(10); if(a<5||a<8&&!open_.length) {const lo=r(12),b0=r(10),e={what:'add',id:'f'+v,lo,hi:lo+1+r(5),b0,b1:Math.min(9,b0+r(4)),tenant:r(3)?null:r(2),reach:r(3)?'all':'seen'}; open_.push(e.id);events.push(e);}
    else if(a<8) events.push({what:'drop',id:open_.splice(r(open_.length),1)[0]}); else {const raw=[],seen=new Set(); for(let k=0;k<4+r(6);k++) {const s=r(services),b=r(10),p=r(14); if(seen.has([s,b,p]+'')) continue; seen.add([s,b,p]+''); raw.push(...make(s,b,p,2+r(20),[0,15,60][r(3)],v));} events.push({what:'late',rows:group(raw)});}}
  const p=spawnSync('python3',['replay.py'],{input:JSON.stringify({services,readings,events}),maxBuffer:1e9,cwd:import.meta.dirname}); assert.equal(p.status,0,String(p.stderr)); const truth=JSON.parse(p.stdout);
  for(const m of Object.keys(METHODS)) {
    const f=join(dir,m+seed); let db=create(f,services,true,g); prepare(db); let h=METHODS[m](db), wrong=0;
    events.forEach((e,i)=>{const d=h.step(e), v=i+1, want=[]; for(let s=0;s<services;s++) if(truth[v-1][s]!==truth[v][s]) want.push(s,truth[v-1][s],truth[v][s]); const got=[]; for(const x of Array.from({length:d.length/3},(_,k)=>d.slice(3*k,3*k+3)).sort((a,b)=>a[0]-b[0])) got.push(...x);
      if(m==='support') {wrong+=JSON.stringify(got)!==JSON.stringify(want);return;} assert.deepEqual(got,want,`${m}, history ${seed}, revision ${v}`); steps++; for(let k=0;k<want.length;k+=3) {if(want[k+2]&~want[k+1]) up++; if(want[k+1]&~want[k+2]) down++;}
      if(v%7===0) {db.close();db=open(f);h=METHODS[m](db);}});
    if(m==='support') blind+=wrong; else {db.close();db=open(f); const q=past(db); for(let v=0;v<=events.length;v++) {assert.deepEqual([...q.all(v)],truth[v],`${m}, reading revision ${v} back`); assert.equal(q.one(seed%services,v),truth[v][seed%services]); checked+=services; const c=q.changes(v); if(v) assert.equal(c.length/3,truth[v].filter((x,s)=>x!==truth[v-1][s]).length);}} db.close();
  }
}
rmSync(dir,{recursive:true}); console.log(`ok ${runs} random histories, two methods: ${steps} steps and ${checked} past answers match a replay of single readings`); console.log(`ok services gained a route ${up} times and lost one ${down} times. The support-only control was wrong on ${blind} of ${runs*30} steps`);
