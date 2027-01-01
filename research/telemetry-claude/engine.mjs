// Synaplicity's current engine on the plain workload. It knows nothing about buckets or builds, so the application must turn each
// correction into a list of routes that no longer hold. Here the in-memory counts do that job, and their time is reported separately.
import {openHistory} from '../../src/sqlite.mjs'; import {prepareClaims} from '../../src/query.mjs';
import {BUCKETS,MASK,PROBE} from './model.mjs';
const d=(text,m={})=>({by:'lab',text,...m}), label=b=>b===PROBE?'p':'b'+b;
export const routeId=(s,b)=>`r${s}-${label(b)}`;
export function load(file,before) { // one source per route in force, one link from it to each claim it supports
  const db=openHistory(file,'telemetry','tick'), records=[];
  before.forEach((_,s)=>{for(let w=0;w<2;w++) records.push({id:`c${s}-${w}`,kind:'claim',known:1,data:d('slow in window')});});
  before.forEach((m,s)=>{for(let b=0;b<=BUCKETS;b++) if(m>>b&1) records.push({id:routeId(s,b),kind:'source',known:1,data:d(label(b))});});
  before.forEach((m,s)=>{for(let b=0;b<=BUCKETS;b++) if(m>>b&1) for(let w=0;w<2;w++) if(MASK[w]>>b&1) records.push({id:`v${s}-${label(b)}-${w}`,kind:'derived',known:1,refs:[routeId(s,b)],data:d('supports',{supports:`c${s}-${w}`})});});
  db.append({path:'main',parent:null,records}); db.close(); return records.length;
}
export function attach(file) {
  let db=openHistory(file,'telemetry','tick'), h=db.load(), tip=h.size, n=0; const base=1, ask=prepareClaims(h.view(base),1);
  return {ask:without=>ask({without}),
    // Durable form: one notice per route, withdrawn again to restore. The prepared graph is reused because only notices are added.
    // A durable append does not refresh a loaded history, so the host adds the same commit to its copy in memory.
    write(targets) {const ids=targets.map(t=>[`n${++n}x${tip}`,t]); const c={path:'main',parent:tip,records:ids.map(([id,t])=>({id,kind:'source',known:1,data:d('correction',{retracts:t})}))};
      tip=db.append(c); if(h.append(c)!==tip) throw Error('the copy in memory fell out of step'); return ids.map(x=>x[0]);},
    now(){return h.withdrawals(tip,1).filter(x=>x[0]==='r');}, close(){db.close();}};
}
export const lostRoutes=(before,after)=>{const out=[]; before.forEach((x,s)=>{const gone=x&~after[s]; if(gone) for(let b=0;b<=BUCKETS;b++) if(gone>>b&1) out.push(routeId(s,b));}); return out;};
// Turn the engine's answer back into route masks, using the links it names for each claim.
export function masks(rows,services,side) {
  const m=[new Uint16Array(services),new Uint16Array(services)];
  for(const r of rows) {const [s,w]=r.id.slice(1).split('-').map(Number); for(const v of r[side].via) {const l=String(v).split('-')[1]; m[w][s]|=1<<(l==='p'?PROBE:+l.slice(1));} if((r[side].status==='supported')!==(m[w][s]!==0)) throw Error('status and routes disagree');}
  return Uint16Array.from(m[0],(x,s)=>x|m[1][s]);
}
