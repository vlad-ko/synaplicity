// Provide a trusted sibling checkout. Reuse the actual inspector and proof code.
import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {performance} from 'node:perf_hooks';
import {compile,readers} from './records.mjs';
import {prepareExpansion} from './expand.mjs';

const file=resolve(process.argv[2]??'../unspoken-geometry','public/platform/case.mjs');
const app=await import(pathToFileURL(file));
let packet;
app.createEvidenceReader(data=>{packet=data;return ()=>[];});
const {direct,jsPacked,nativeReuse}=readers(packet,null,compile(true));
const build=compile(false,true);
const variants=[
  ['direct',direct],['jsPacked',jsPacked],['nativeReuse',nativeReuse],
  ['jsTwoReads',()=>prepareExpansion(packet,null,true)],
  ['jsExpand',()=>prepareExpansion(packet),true],
  ['nativeExpand',()=>prepareExpansion(packet,build),true]
];
const cases=[];
for(const branch of ['main','backup','main-late','backup-late'])
  for(let mask=0;mask<2**app.sources.length;mask++)
    for(const person of app.people){
      const without=app.sources.filter((_,i)=>mask&(1<<i)).map(([id])=>id);
      const req={claim:person.toLowerCase(),without};
      cases.push([req,branch,app.evidence(req,branch)]);
    }
const report={cases:cases.length};
const trials=variants.map(([name,make,oneCall])=>{
  const start=performance.now();
  const read=make();
  const setupUs=(performance.now()-start)*1000;
  const inspect=(oneCall?app.createRouteInspector:app.createEvidenceReader)(()=>read);
  for(const [req,branch,expected] of cases) assert.deepEqual(inspect(req,branch),expected);
  if(oneCall) Object.assign(report,{imageBytes:read.imageBytes,indexBytes:read.indexBytes});
  return {name,inspect,setupUs,times:[]};
});
let checksum;
for(let round=0;round<30;round++){
  for(let i=0;i<trials.length;i++){
    const trial=trials[(round+i)%trials.length];
    const start=performance.now();
    let sum=0;
    for(const [req,branch] of cases){
      const {routes}=trial.inspect(req,branch);
      for(const route of routes) sum+=route.inputs[0].record.data.text.length+Number(route.active);
    }
    const us=(performance.now()-start)*1000/cases.length;
    checksum??=sum;
    assert.equal(sum,checksum);
    if(round>=6) trial.times.push(us);
  }
}
for(const {name,times,setupUs} of trials){
  times.sort((a,b)=>a-b);
  report[name]=[setupUs,(times[11]+times[12])/2,times[22]].map(x=>+x.toFixed(3));
}
console.log(JSON.stringify(report));
