// One pinned history. Keep total record count fixed while varying path depth.
import assert from 'node:assert/strict';
import {history} from '../src/history.mjs';
import {performance} from 'node:perf_hooks';

const depth=Number(process.argv[2]??512);
const n=4096;
assert.ok(Number.isInteger(depth)&&depth>=0&&depth<n);
const rows=Array.from({length:n},(_,i)=>({id:'r'+i,known:1,kind:'source',data:{by:'test',text:String(i)}}));
const heap=()=>{global.gc();return process.memoryUsage().heapUsed;};
const base=heap();
const store=history('test','step');
let t=performance.now();
let pin=store.append({path:'main',parent:null,records:rows.slice(0,n-depth)});
for(let i=n-depth;i<n;i++) pin=store.append({path:'p'+i,parent:pin,records:[rows[i]]});
const setup=performance.now()-t;
const built=heap();
t=performance.now();
const cache=new Map(store.view(pin).records.map(r=>[r.id,r]));
const cacheMs=performance.now()-t;
const extra=heap()-built;
const readers={
  point:id=>store.get(pin,id),
  cached:id=>structuredClone(cache.get(id)??null),
  full:id=>store.view(pin).records.find(row=>row.id===id)??null
};
const result={depth,setup,heap:built-base,cacheMs,extra};
for(const [label,id,expected] of [['root','r0',rows[0]],['tip','r4095',rows.at(-1)],['miss','absent',null]]){
  result[label]={};
  for(const [name,read] of Object.entries(readers)){
    assert.deepEqual(read(id),expected);
    const count=name==='full'?1:1000;
    const samples=[];
    for(let round=0;round<14;round++){
      let hits=0;
      const start=performance.now();
      for(let i=0;i<count;i++) if(read(id)?.id===id) hits++;
      const elapsed=performance.now()-start;
      assert.equal(hits,expected?count:0);
      if(round>=3) samples.push(elapsed*1000/count);
    }
    result[label][name]=samples.sort((a,b)=>a-b)[5];
  }
}
console.log(JSON.stringify(result));
