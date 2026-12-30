// Pass a trusted checkout of Unspoken Geometry as the first argument.
import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {performance} from 'node:perf_hooks';
import {compile,readers} from './records.mjs';

const file=resolve(process.argv[2]??'../unspoken-geometry','public/platform/case.mjs');
const {createEvidenceReader,evidence,sources,people}=await import(pathToFileURL(file));
const build=compile();
let packet;
createEvidenceReader(data=>{packet=data;return ()=>[];});
const factories=readers(packet,build,compile(true));
const cases=[];
for(const branch of ['main','backup','main-late','backup-late'])
  for(let mask=0;mask<2**sources.length;mask++)
    for(const person of people){
      const without=sources.filter((_,i)=>mask&(1<<i)).map(([id])=>id);
      const request={claim:person.toLowerCase(),without};
      cases.push([request,branch,evidence(request,branch)]);
    }
const report={cases:cases.length,records:packet.commits.flatMap(c=>c.records).length};
const trials=Object.entries(factories).map(([name,make])=>{
  const t=performance.now();
  const read=make();
  const setupUs=(performance.now()-t)*1000;
  const inspect=createEvidenceReader(()=>read);
  for(const [req,branch,expected] of cases) assert.deepEqual(inspect(req,branch),expected);
  // A whole packet can contain IDs absent at the requested pin.
  for(let pin=1;pin<=packet.commits.length;pin++){
    const ids=packet.commits.flatMap(c=>c.records.map(r=>r.id)).concat('missing');
    assert.deepEqual(read(pin,ids),factories.direct()(pin,ids));
  }
  return {name,setupUs,indexBytes:read.indexBytes,inspect,read};
});
function measure(label,fn,n){
  const samples=trials.map(()=>[]);
  let expected;
  for(let round=0;round<24;round++){
    for(let i=0;i<trials.length;i++){
      const k=(i+round)%trials.length;
      const start=performance.now();
      const sum=fn(trials[k]);
      const us=(performance.now()-start)*1000/n;
      expected??=sum;
      assert.equal(sum,expected);
      if(round>=3) samples[k].push(us);
    }
  }
  report[label]={};
  trials.forEach(({name},i)=>{
    const values=samples[i].sort((a,b)=>a-b);
    report[label][name]=[values[10],values[19]].map(x=>+x.toFixed(3));
  });
}
report.setupUs=Object.fromEntries(trials.map(t=>[t.name,+t.setupUs.toFixed(1)]));
report.packedBytes=trials.at(-1).indexBytes;
measure('inspectorUs',({inspect})=>{
  let sum=0;
  for(const [req,branch] of cases) {
    const {routes}=inspect(req,branch);
    for(const route of routes) sum+=route.inputs[0].record.data.text.length+Number(route.active);
  }
  return sum;
},cases.length);
for(const width of [1,4,64]){
  const keys=Array.from({length:width},(_,i)=>['clock','gate','call','ticket'][i%4]);
  measure('perRecordUs'+width,({read})=>{
    let sum=0;
    for(let i=0;i<1024/width;i++)
      for(const r of read(i%4+1,keys)) sum+=r.data.text.length;
    return sum;
  },1024);
}
console.log(JSON.stringify(report));
