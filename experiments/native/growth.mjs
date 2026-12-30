// One isolated process per method, read ratio and repeat. Run on Linux.
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
import {mkdtempSync,rmSync} from 'node:fs';
import {tmpdir,cpus} from 'node:os';
import {join,dirname} from 'node:path';
import {performance} from 'node:perf_hooks';
import {history} from '../../src/history.mjs';
import {followExpansion,prepareExpansion} from './expand.mjs';

function trace(){
  const by='studio';
  const base={id:'report',kind:'source',known:0,data:{by,text:'Interview aired live'}};
  const steps=[{commit:{parent:null,path:'main',records:[base]}}];
  for(let round=1;round<=16;round++) for(let branch=0;branch<8;branch++){
    const parent=round===1?1:steps.length+1-8;
    const previous=round===1?base:steps[parent-1].commit.records[0];
    const notice={id:'n'+round,kind:'source',known:round,
      data:{by,text:'Correction '+round+' on path '+branch,retracts:previous.id}};
    const route={id:'r'+round,kind:'derived',known:round,refs:[notice.id,previous.id],
      data:{by,text:'Check both reports'}};
    steps.push({commit:{parent,path:'b'+branch,records:[notice,route]},
      keys:[route.id],expected:[route,notice,previous]});
  }
  return steps;
}

function reader(method,store,build){
  if(method==='incremental') return followExpansion(store,build);
  if(method==='rebuild'){
    let read;
    return {sync(){read=prepareExpansion(store.toJSON(),build);},read:(p,k)=>read(p,k)};
  }
  if(method==='snapshot'){
    // Simple competing strategy. Copy the parent's map, share frozen strings.
    const maps=[new Map()];
    return {sync(){
      const {parent,records}=store.commit(store.size);
      const map=new Map(maps[parent??0]);
      for(const row of records) map.set(row.id,{refs:row.refs,body:JSON.stringify(row)});
      maps.push(map);
    },read(pin,keys){
      const rows=keys.map(k=>maps[pin].get(k));
      const refs=new Set(rows.flatMap(r=>r.refs??[]));
      const bodies=rows.map(r=>r.body);
      for(const key of refs) bodies.push(maps[pin].get(key).body);
      return JSON.parse('['+bodies.join(',')+']');
    }};
  }
  assert.equal(method,'direct');
  return {sync(){},read(pin,keys){
    const rows=keys.map(k=>store.get(pin,k));
    const refs=new Set(rows.flatMap(r=>r.refs??[]));
    return rows.concat(Array.from(refs,k=>store.get(pin,k)));
  }};
}

function run(method,ratio,build,steps,verify){
  const start=performance.now();
  const store=history('studio','step');
  const index=reader(method,store,build);
  let sum=0;
  for(let i=0;i<steps.length;i++){
    const pin=store.append(steps[i].commit);
    index.sync();
    if(!i) continue;
    for(let j=0;j<ratio;j++){
      // Three current reads for each earlier pin.
      const target=j%4===3 ? 2+((i*17+j*23)%i) : pin;
      const {keys,expected}=steps[target-1];
      const result=index.read(target,keys);
      if(verify) assert.deepEqual(result,expected);
      sum+=result[1].data.text.length+result[2].known;
    }
  }
  const ms=performance.now()-start;
  if(verify){
    for(let i=1;i<steps.length;i++){
      assert.deepEqual(index.read(i+1,steps[i].keys),steps[i].expected);
      assert.equal(store.withdrawals(i+1,16).includes('report'),steps[i].commit.records[0].known%2===1);
    }
  }
  return {ms,sum,indexBytes:index.indexBytes,imageBytes:index.imageBytes};
}

if(process.argv[2]==='worker'){
  const [method,ratio,lib]=process.argv.slice(3);
  const build=['incremental','rebuild'].includes(method)?createRequire(import.meta.url)(lib):null;
  const steps=trace();
  const oracle=run(method,+ratio,build,steps,true);
  global.gc();
  const result=run(method,+ratio,build,steps,false);
  assert.equal(result.sum,oracle.sum);
  console.log(JSON.stringify({method,ratio:+ratio,...result,maxRSSKiB:process.resourceUsage().maxRSS}));
}else{
  const dir=mkdtempSync(join(tmpdir(),'growth-'));
  try {
    const lib=join(dir,'expand.node'),cxx=process.env.CXX||'g++';
    execFileSync(cxx,['-std=c++17','-O3','-fPIC','-shared','-I'+join(dirname(process.execPath),'../include/node'),
      '-I/usr/include/node',fileURLToPath(new URL('./expand.cpp',import.meta.url)),'-o',lib]);
    console.log(JSON.stringify({platform:process.platform,arch:process.arch,cpu:cpus()[0]?.model,
      node:process.version,compiler:execFileSync(cxx,['--version'],{encoding:'utf8'}).split('\n')[0]}));
    const methods=['direct','snapshot','incremental','rebuild'],checks=new Map();
    for(let round=0;round<4;round++) for(const ratio of [1,10,100]) for(let i=0;i<4;i++){
      const method=methods[(round+i)%4];
      const args=['--expose-gc',fileURLToPath(import.meta.url),'worker',method,String(ratio),lib];
      const result=JSON.parse(execFileSync(process.execPath,args,{encoding:'utf8'}));
      if(!checks.has(ratio)) checks.set(ratio,result.sum);
      assert.equal(result.sum,checks.get(ratio));
      console.log(JSON.stringify({round,...result}));
    }
  } finally {rmSync(dir,{recursive:true,force:true});}
}
