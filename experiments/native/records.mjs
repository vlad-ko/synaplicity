import {execFileSync} from 'node:child_process';
import {createRequire} from 'node:module';
import {mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {restore} from '../../src/history.mjs';

export function compile(reuse=false,expand=false){
  const dir=mkdtempSync(join(tmpdir(),'synaplicity-binding-'));
  try {
    const output=join(dir,'index.node');
    const source=fileURLToPath(new URL(expand?'./expand.cpp':'./bridge.cpp',import.meta.url));
    const headers=join(dirname(process.execPath),'../include/node');
    execFileSync(process.env.CXX||'g++',['-std=c++17','-O3','-fPIC','-shared','-Wall','-Wextra',
      ...(reuse?['-DREUSE_PAIRS']:[]),'-I'+headers,'-I/usr/include/node',source,'-o',output]);
    return createRequire(import.meta.url)(output);
  } finally {rmSync(dir,{recursive:true,force:true});}
}

// JS control for the same index shape, without marshalling.
export function portable(edits){
  const count=edits.length/3;
  const roots=new Uint32Array(1+count),nodes=new Uint32Array(2+16*count);
  let used=0;
  for(let i=0;i<count;i++){
    const key=edits[3*i+1];
    let old=roots[edits[3*i]];
    roots[i+1]=used+1;
    for(let bit=7;bit>=0;bit--){
      const side=(key>>>bit)&1;
      used++;
      nodes[2*used]=nodes[2*old];
      nodes[2*used+1]=nodes[2*old+1];
      old=nodes[2*old+side];
      nodes[2*used+side]=bit?used+1:edits[3*i+2];
    }
  }
  return (pin,key)=>{
    let n=roots[pin];
    for(let bit=7;bit>=0;bit--) n=nodes[2*n+((key>>>bit)&1)];
    return n;
  };
}

// Trusted, already validated history. Encode each batch as a chain of
// internal edits. Expose only its final root to preserve atomic revisions.
export function packed(packet,build,scalar=false,reuse=false){
  const ids=new Map(), rows=[null], pins=[0], words=[];
  for(const {parent,records} of packet.commits){
    let prev=pins[parent??0];
    if(prev===undefined||!records.length) throw new Error('Invalid commit');
    for(const record of records){
      if(!ids.has(record.id)) ids.set(record.id,ids.size);
      if(ids.size>256) throw new RangeError('Prototype supports 256 distinct IDs');
      const value=rows.push(record)-1;
      words.push(prev,ids.get(record.id),value);
      prev=value;
    }
    pins.push(prev);
  }
  const edits=Uint32Array.from(words);
  const lookup=build?build(edits.buffer):portable(edits);
  const buffers=new Map();
  const copy=i=>i?structuredClone(rows[i]):null;
  function read(revision,keys){
    if(!Number.isSafeInteger(revision)||!pins[revision]) throw new RangeError('Unknown revision');
    const pin=pins[revision];
    if(!build) return keys.map(k=>ids.has(k)?copy(lookup(pin,ids.get(k))):null);
    if(!keys.length) return [];
    if(scalar) return keys.map(k=>ids.has(k)?
      copy(new Uint32Array(lookup(Uint32Array.of(pin,ids.get(k)).buffer))[0]):null);
    // Keep small common widths only. One synchronous call owns the buffer.
    const pairs=buffers.get(keys.length)??new Uint32Array(keys.length*2);
    if(reuse && keys.length<=64) buffers.set(keys.length,pairs);
    for(let i=0;i<keys.length;i++){
      const key=ids.get(keys[i]);
      // Empty root for unknown keys.
      pairs[2*i]=key===undefined?0:pin;
      pairs[2*i+1]=key??0;
    }
    const result=lookup(pairs.buffer);
    const values=reuse?pairs:new Uint32Array(result);
    const records=new Array(keys.length);
    for(let i=0;i<keys.length;i++) records[i]=copy(values[i]);
    return records;
  }
  read.indexBytes=12+68*(rows.length-1);
  return read;
}

export function readers(packet,build,reuseBuild){
  const store=restore(packet);
  return {
    direct:()=> (pin,ids)=>ids.map(id=>store.get(pin,id)),
    prepared:()=>{
      const get=store.prepareGet();
      return (pin,ids)=>ids.map(id=>get(pin,id));
    },
    jsPacked:()=>packed(packet,null),
    nativeSingle:()=>packed(packet,build,true),
    nativeBatch:()=>packed(packet,build),
    nativeReuse:()=>packed(packet,reuseBuild,false,true)
  };
}
