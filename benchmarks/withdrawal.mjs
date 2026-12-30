// Synthetic telemetry: each site has a local sensor and a common clock.
// Two independent checks at each site feed a join. Every report may have
// several supporting sites. Claims can lose routes without losing support.
import {prepareClaims} from '../src/query.mjs';
import assert from 'node:assert/strict';
import {performance} from 'node:perf_hooks';
import {pathToFileURL} from 'node:url';

export function telemetry(sites, stages, reports) {
  const records = [];
  function add(id, kind, refs=[], supports) {
    records.push({id,kind,refs,known:1,data:{by:'fixture',text:id,supports}});
    return id;
  }
  for (let i=0;i<reports;i++) add('report-'+i,'claim');
  add('clock','source');
  for (let i=0;i<sites;i++) {
    const local = add('sensor-'+i,'source');
    const left = add('left-'+i,'derived',[local,'clock']);
    const right = add('right-'+i,'derived',[local,'clock']);
    let tail = add('join-'+i,'derived',[left,right]);
    for (let j=0;j<stages;j++) tail=add('step-'+i+'-'+j,'derived',[tail]);
    // A direct edge can discover this node before its longer input path.
    add('route-'+i,'derived',[local,tail],'report-'+(i%reports));
  }
  return {records,allow:()=>true,rules:new Map(),revision:'telemetry-v1',start:1};
}

// Simple fixture-only competitor. Resolve the support routes directly
// from input records. No filtering, custom rules or history in this model.
export function reference(view) {
  const byClaim=new Map(), steps=[];
  for (const r of view.records) {
    if (r.kind==='claim') byClaim.set(r.id,[]);
    else steps.push(r);
    if (r.data.supports) byClaim.get(r.data.supports).push(r.id);
  }
  return ({without}) => {
    const down=new Set(without);
    for (const r of steps) if (r.refs.some(id=>down.has(id))) down.add(r.id);
    return Array.from(byClaim,([id,all])=>{
      const via=all.filter(r=>!down.has(r));
      return {id,via,status:via.length?'supported':'unsupported',
        change:via.length===all.length?'unchanged':via.length?'fewer-routes':'lost'};
    });
  };
}

// Stronger competitor for short source lists. Flatten each route to its
// required sources once. Converging paths can make these sets expensive.
export function flattened(view) {
  const deps=new Map(), claims=new Map();
  for (const {kind,id,refs,data} of view.records) {
    if (kind==='claim') { claims.set(id,[]); continue; }
    const required=kind==='source'?[id]:[...new Set(refs.flatMap(r=>deps.get(r)))];
    deps.set(id,required);
    if (data.supports) claims.get(data.supports).push({id,required});
  }
  return ({without})=>{
    const off=new Set(without);
    return Array.from(claims,([id,all])=>{
      const via=all.filter(a=>!a.required.some(s=>off.has(s))).map(a=>a.id);
      return {id,via,status:via.length?'supported':'unsupported',
        change:via.length===all.length?'unchanged':via.length?'fewer-routes':'lost'};
    });
  };
}

export function summary(result) {
  return result.rows.map(({id,after:{via,status},change})=>({id,via,status,change}));
}

if (process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  const view=telemetry(1024,93,64);
  console.log(process.version,process.platform,process.arch,view.records.length,'records');
  const build = (name,fn) => {
    const start=performance.now();
    const run=fn();
    console.log(name,'setup ms',(performance.now()-start).toFixed(2));
    return run;
  };
  const simple=build('reference',()=>reference(view));
  const flat=build('flattened',()=>flattened(view));
  const compare=build('prepared',()=>prepareClaims(view,1));
  const prepared=q=>summary(compare(q));
  for (const [label,count,ids] of [
    ['local',120,i=>['sensor-'+(i*71%1024)]],
    ['all routes to one report',80,i=>Array.from({length:16},(_,k)=>'sensor-'+(64*k+i%64))],
    ['global',24,()=>['clock']]
  ]) {
    const timings = [[],[],[]];
    for(let i=0;i<count+8;i++){
      const query={without:ids(i)}, answers=[];
      for(const k of [i%3,(i+1)%3,(i+2)%3]){
        const fn=[simple,flat,prepared][k];
        const start=performance.now();
        answers[k]=fn(query);
        if(i>=8) timings[k].push(performance.now()-start);
      }
      assert.deepEqual(answers[1],answers[0]);
      assert.deepEqual(answers[2],answers[0]);
    }
    for(const [k,values] of timings.entries()){
      values.sort((a,b)=>a-b);
      console.log(label,['reference','flattened','prepared'][k],count,'p50/p95 ms',
        ...[.5,.95].map(p=>values[Math.ceil(count*p)-1].toFixed(3)));
    }
  }
}
