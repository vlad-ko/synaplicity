// Run with Node 24 on little-endian Linux with a C++17 compiler.
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {mkdtempSync,writeFileSync,readFileSync,rmSync} from 'node:fs';
import {tmpdir,endianness} from 'node:os';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {DatabaseSync} from 'node:sqlite';
import {performance} from 'node:perf_hooks';

assert.equal(endianness(),'LE');
const keys=256, branches=32, steps=1024, edits=keys+branches*steps, probes=65536;
const changes=new Uint32Array(3*edits), queries=new Uint32Array(2*probes);
const expected=new Uint32Array(probes);
let seed=9321;
function random(n) {
  seed=(Math.imul(seed,1664525)+1013904223)>>>0;
  return Math.floor(seed*n/4294967296);
}
for(let i=0;i<edits;i++){
  const root=i<keys, first=(i-keys)%steps===0;
  const key=root?i:random(keys);
  // 0 withdraws the current value. Later assignments can restore it.
  changes.set([root?i:first?keys:i,key,!root && i%5===0?0:i+1],3*i);
}
for(let i=0;i<probes;i++){
  const pin=keys+random(edits-keys+1), key=random(keys);
  queries.set([pin,key],2*i);
  // Independent oracle follows the recorded parent links.
  for(let p=pin;p;p=changes[3*(p-1)]) {
    if(changes[3*(p-1)+1]===key){expected[i]=changes[3*(p-1)+2];break;}
  }
}
const checksum=values=>values.reduce((a,b)=>(a+b)>>>0,0);
const sum=checksum(expected);
const median=a=>a.slice(3).sort((a,b)=>a-b)[5];
const results={};
function report(name,buildMs,bytes,times){
  results[name]={buildMs:+buildMs.toFixed(3),bytes,nsPerLookup:+(median(times)*1e6/probes).toFixed(1)};
}
function run(name,build) {
  const answers=new Uint32Array(probes), times=[];
  const start=performance.now();
  const index=build();
  for(let i=0;i<edits;i++) index.put(i+1,changes[3*i],changes[3*i+1],changes[3*i+2]);
  index.finish?.();
  const ms=performance.now()-start;
  const get=index.get;
  for(let run=0;run<14;run++){
    const t=performance.now();
    for(let i=0;i<probes;i++) answers[i]=get(queries[2*i],queries[2*i+1]);
    times.push(performance.now()-t);
    assert.equal(checksum(answers),sum);
  }
  assert.deepEqual(answers,expected);
  report(name,ms,index.bytes(),times);
  index.close?.();
  return index;
}
function packed() {
  const roots=new Uint32Array(edits+1), nodes=new Uint32Array(2*(1+8*edits));
  let used=0;
  return {roots,nodes,bytes:()=>roots.byteLength+nodes.byteLength,
    put(pin,parent,key,value){
      let old=roots[parent];
      roots[pin]=used+1;
      for(let bit=7;bit>=0;bit--){
        const side=(key>>>bit)&1;
        used++;
        nodes[2*used]=nodes[2*old];
        nodes[2*used+1]=nodes[2*old+1];
        old=nodes[2*old+side];
        nodes[2*used+side]=bit?used+1:value;
      }
    },
    get(pin,key){
      let n=roots[pin];
      for(let bit=7;bit>=0;bit--) n=nodes[2*n+((key>>>bit)&1)];
      return n;
    }
  };
}
function dense(){
  const data=new Uint32Array((edits+1)*keys);
  return {bytes:()=>data.byteLength,
    put(pin,parent,key,value){
      data.copyWithin(pin*keys,parent*keys,(parent+1)*keys);
      data[pin*keys+key]=value;
    },
    get:(pin,key)=>data[pin*keys+key]
  };
}
function sqlite(){
  const db=new DatabaseSync(':memory:');
  db.exec('CREATE TABLE log(branch INTEGER,k INTEGER,pin INTEGER,v INTEGER,PRIMARY KEY(branch,k,pin)) WITHOUT ROWID; BEGIN');
  const insert=db.prepare('INSERT INTO log VALUES(?,?,?,?)');
  const query=db.prepare('SELECT v FROM log WHERE branch=? AND k=? AND pin<=? ORDER BY pin DESC LIMIT 1');
  query.setReturnArrays(true);
  const branch=pin=>pin<=keys?0:Math.ceil((pin-keys)/steps);
  return {
    put(pin,parent,key,value){insert.run(branch(pin),key,pin,value);},
    finish(){db.exec('COMMIT');},
    get(pin,key){return (query.get(branch(pin),key,pin)??query.get(0,key,keys))[0];},
    bytes:()=>db.prepare('SELECT page_size*page_count AS n FROM pragma_page_size,pragma_page_count').get().n,
    close:()=>db.close()
  };
}
const bytes=a=>Buffer.from(a.buffer);
const cwd=mkdtempSync(join(tmpdir(),'synaplicity-'));
try {
  const source=fileURLToPath(new URL('./index.cpp',import.meta.url));
  execFileSync(process.env.CXX||'g++',['-O3','-std=c++17','-Wall','-Wextra',source,'-o','native'],{cwd});
  writeFileSync(join(cwd,'trace.bin'),Buffer.concat([bytes(changes),bytes(queries)]));
  const packedIndex=run('jsPacked',packed);
  const [build,...samples]=execFileSync('./native',[],{cwd,encoding:'utf8'}).trim().split(/\s+/).map(Number);
  assert.equal(samples.length,28);
  for(let i=1;i<samples.length;i+=2) assert.equal(samples[i],sum);
  const image=Buffer.concat([bytes(packedIndex.roots),bytes(packedIndex.nodes),bytes(expected)]);
  assert.ok(readFileSync(join(cwd,'index.bin')).equals(image),'native index or results differ');
  report('cppPacked',build,packedIndex.bytes(),samples.filter((_,i)=>i%2===0));
  run('jsDense',dense);
  run('nodeSQLite',sqlite);
  console.log(JSON.stringify({node:process.version,sqlite:process.versions.sqlite,edits,probes,results}));
} finally {rmSync(cwd,{recursive:true,force:true});}
