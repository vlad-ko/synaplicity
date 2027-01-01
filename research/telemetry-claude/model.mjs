// The shared workload from #53. Every reading comes from a formula, so nothing here is real telemetry.
// A "group" is what gets stored: one service, one bucket, one build and one arrival batch, with counts.
import {createHash} from 'node:crypto';
export const BUCKETS=10, READINGS=1000, PROBE=10, LATE=100; // LATE: the revision at which a late batch of readings arrives
export const WINDOWS=[[0,5],[4,9]], MASK=WINDOWS.map(([a,b])=>{let m=1<<PROBE; for(let i=a;i<=b;i++) m|=1<<i; return m;});
export const tenantOf=s=>Math.floor(s/100), buildOf=s=>s%100, probed=s=>(tenantOf(s)+buildOf(s))%4===0;
// mixed: readings from i=400 come from the next build, mid-rollout. When that build's number is even, its readings never look slow.
export const buildAt=(s,i,mixed)=>mixed&&i>=400?(buildOf(s)+1)%100:buildOf(s);
export function duration(s,b,i,mixed) {
  const limit=(tenantOf(s)+buildOf(s)+b)%5===0?20:2, mute=mixed&&i>=400&&buildAt(s,i,mixed)%2===0;
  return !mute&&(37*i+s)%100<limit?800+i%200:50+i%70;
}
// Walk every modeled reading and keep only the counts.
export function summarise(services,mixed) {
  const per=mixed?2:1, g={service:[],bucket:[],build:[],n:[],slow:[]};
  for(let s=0;s<services;s++) for(let b=0;b<BUCKETS;b++) {
    const n=[0,0], slow=[0,0];
    for(let i=0;i<READINGS;i++) {const k=mixed&&i>=400?1:0; n[k]++; if(duration(s,b,i,mixed)>=500) slow[k]++;}
    for(let k=0;k<per;k++) {g.service.push(s);g.bucket.push(b);g.build.push(buildAt(s,k?400:0,mixed));g.n.push(n[k]);g.slow.push(slow[k]);}
  }
  return g;
}
// A late batch: 1,000 more readings per service on build 3, bucket 4, one in two slow.
export const lateRows=services=>Array.from({length:services},(_,s)=>s).filter(s=>buildOf(s)===3).map(s=>({service:s,bucket:4,build:3,n:1000,slow:500}));
// A correction sets aside readings by build range, bucket range and, if given, one tenant.
// reach 'all' also covers readings that arrive later. reach 'seen' covers only those already stored.
const fix=(id,lo,hi,b0,b1,tenant=null,reach='all')=>({id,lo,hi,b0,b1,tenant,reach});
export const C={one:fix('one',0,1,4,5),ten:fix('ten',0,10,4,5),hundred:fix('hundred',0,100,4,5),tenant:fix('tenant',0,100,4,5,0),overlap:fix('overlap',5,20,5,6),tenSeen:fix('tenSeen',0,10,4,5,null,'seen')};
// Each scenario is a list of steps from the same base. The answer after the last step is checked.
export const SCENARIOS={
  'builds under 1':[['add','one']], 'builds under 10':[['add','ten']], 'builds under 100':[['add','hundred']], 'tenant 0 only':[['add','tenant']],
  'restored':[['add','ten'],['drop','ten']], 'overlapping':[['add','ten'],['add','overlap']], 'overlap, first restored':[['add','ten'],['add','overlap'],['drop','ten']],
  'late readings, covered':[['add','ten'],['late']], 'late readings, kept':[['add','tenSeen'],['late']], 'as known before the correction':[['add','ten'],['ask',0]]
};
// Answers are two 11-bit masks per service: evidence before and after corrections. Bit b is bucket b, bit 10 is the probe.
export const digest=(before,after)=>createHash('sha256').update(Buffer.from(Uint16Array.from(before).buffer)).update(Buffer.from(Uint16Array.from(after).buffer)).digest('hex').slice(0,16);
const names=m=>{const r=[]; for(let b=0;b<BUCKETS;b++) if(m>>b&1) r.push('bucket '+b); if(m>>PROBE&1) r.push('probe'); return r;};
export function kind(x,y) { // x, y: one claim's routes before and after
  if(x===y) return 'unchanged'; if(!y) return 'lost'; if(!x) return 'gained'; if((x&y)===y) return 'fewer routes'; if((x&y)===x) return 'more routes'; return 'replaced';
}
const row=(s,w,x,y)=>({service:s,claim:w,supported:y!==0,change:kind(x,y),routes:names(y),lost:names(x&~y),gained:names(y&~x)});
export function allRows(before,after) {const out=[]; for(let s=0;s<after.length;s++) for(let w=0;w<2;w++) out.push(row(s,w,before[s]&MASK[w],after[s]&MASK[w])); return out;}
export function changedRows(sparse) {const out=[]; for(let k=0;k<sparse.length;k+=3) for(let w=0;w<2;w++) {const x=sparse[k+1]&MASK[w],y=sparse[k+2]&MASK[w]; if(x!==y) out.push(row(sparse[k],w,x,y));} return out;}
export function tally(before,after) {const t={}; for(let s=0;s<after.length;s++) for(let w=0;w<2;w++) {const k=kind(before[s]&MASK[w],after[s]&MASK[w]); t[k]=(t[k]||0)+1;} return t;}
