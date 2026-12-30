import test from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync,spawnSync} from 'node:child_process';
import {endianness} from 'node:os';
import {fileURLToPath} from 'node:url';

test('native and portable path copying agree on the entire image and every answer',t=>{
  if(process.platform!=='linux'||endianness()!=='LE'||spawnSync(process.env.CXX||'g++',['--version']).error)
    return t.skip('requires little-endian Linux and C++17');
  const script=fileURLToPath(new URL('../experiments/native/run.mjs',import.meta.url));
  const report=JSON.parse(execFileSync(process.execPath,[script],{encoding:'utf8'}));
  assert.equal(report.probes,65536);
  assert.equal(report.results.cppPacked.bytes,report.results.jsPacked.bytes);
});

import {compile,readers,packed} from '../experiments/native/records.mjs';
import {history} from '../src/history.mjs';

test('Node binding replays batches, divergent pins, missing keys and reused buffers',t=>{
  if(process.platform!=='linux'||endianness()!=='LE'||spawnSync(process.env.CXX||'g++',['--version']).error)
    return t.skip('requires little-endian Linux and C++17');
  const binding=compile(), reuse=compile(true);
  for(const build of [binding,reuse]){
    assert.throws(()=>build(new ArrayBuffer(4)),/triples/);
    assert.throws(()=>build(Uint32Array.of(1,0,1).buffer),/edit/);
    assert.throws(()=>build(Uint32Array.of(0,256,1).buffer),/edit/);
    const get=build(Uint32Array.of(0,255,1).buffer);
    assert.throws(()=>get(new ArrayBuffer(12)),/pairs/);
    assert.throws(()=>get(Uint32Array.of(2,255).buffer),/lookup/);
    assert.throws(()=>get(Uint32Array.of(1,256).buffer),/lookup/);
    assert.equal(new Uint32Array(get(Uint32Array.of(1,255).buffer))[0],1);
  }
  const store=history('reports','step');
  const row=(id,text=id)=>({id,kind:'source',known:1,data:{by:'test',text}});
  const root=store.append({path:'main',parent:null,records:[row('a'),row('b')]});
  const left=store.append({path:'left',parent:root,records:[row('c','left')]});
  const right=store.append({path:'main',parent:root,records:[row('c','right')]});
  const child=store.append({path:'nested',parent:left,records:[
    {...row('notice'),data:{by:'test',text:'withdrawn',retracts:'b'}},
    {...row('reverse'),data:{by:'test',text:'restored',retracts:'notice'}}
  ]});
  for(const make of Object.values(readers(store.toJSON(),binding,reuse))){
    const read=make();
    for(const pin of [left,right,child,root,child,left]){
      for(const ids of [['c','b','a'],['missing','c','missing'],['notice','reverse'],[],Array(65).fill('c')])
        assert.deepEqual(read(pin,ids),ids.map(id=>store.get(pin,id)));
      read(pin,['a'])[0].data.text='edited';
      assert.equal(read(pin,['a'])[0].data.text,'a');
      assert.throws(()=>read(999,['a']),/revision/);
    }
  }
  const large=history('reports','step');
  large.append({path:'main',parent:null,records:Array.from({length:257},(_,i)=>row('r'+i))});
  assert.throws(()=>packed(large.toJSON(),binding),/256/);
});

import {prepareExpansion} from '../experiments/native/expand.mjs';

test('one-hop expansion keeps pinned payloads, order, UTF-8 and independent results',t=>{
  if(process.platform!=='linux'||endianness()!=='LE'||spawnSync(process.env.CXX||'g++',['--version']).error)
    return t.skip('requires little-endian Linux and C++17');
  const native=compile(false,true);
  const h=history('file','step');
  const row=(id,text,refs=[])=>({id,kind:refs.length?'derived':'source',known:1,refs,data:{by:'desk',text}});
  const base=h.append({path:'main',parent:null,records:[row('shared','Київ ☕'),row('input','"test"')]});
  const branch=(path,text)=>h.append({path,parent:base,records:[
    row('local',text),row('a','first',['local','shared']),row('b','second',['shared','input'])
  ]});
  const x=branch('x','early'), y=branch('y','late');
  const nested=h.append({path:'z',parent:x,records:[row('c','nested',['a','b'])]});
  for(const build of [undefined,native]){
    const packet=h.toJSON(),read=prepareExpansion(packet,build);
    packet.commits[0].records[0].data.text='edited';
    for(const pin of [x,y,nested,x]){
      const rows=read(pin,['b','a','b']);
      assert.deepEqual(rows,['b','a','b','shared','input','local'].map(id=>h.get(pin,id)));
      rows[3].data.text='changed';
    }
    assert.deepEqual(read(nested,['c']).map(r=>r.id),['c','a','b']);
    assert.deepEqual(read(x,[]),[]);
    assert.throws(()=>read(base,['a']),/Missing record/);
    assert.throws(()=>read(x,['c']),/Missing record/);
    assert.throws(()=>read(x,['unknown']),/Unknown record/);
    assert.throws(()=>read(x,Array(257).fill('a')),/limit/);
    assert.throws(()=>read(999,[]),/pin/);
  }
  const image=(...words)=>Uint32Array.of(...words).buffer;
  assert.throws(()=>native(image(1,0,0,0,100,0)),/Short body/);
  assert.throws(()=>native(image(1,0,0,1,2,256,0)),/premise/);
  assert.throws(()=>native(image(1,0,0,0,2,0,0)),/Trailing/);
  const lookup=native(image(1,0,0,0,2,0x7d7b));
  assert.throws(()=>lookup(image(2,0)),/pin/);
  assert.throws(()=>lookup(image(1,256)),/key/);
  assert.equal(lookup(image(1,0)),'[{}]');
});

import {followExpansion} from '../experiments/native/expand.mjs';
test('incremental expansion preserves past revisions and rejects partial native writes',t=>{
  if(process.platform!=='linux'||endianness()!=='LE'||spawnSync(process.env.CXX||'g++',['--version']).error)
    return t.skip('requires little-endian Linux and C++17');
  const native=compile(false,true);
  const h=history('case','step');
  const images=[];
  const reader=followExpansion(h,initial=>{
    const call=native(initial);
    images.push(initial.byteLength);
    return buffer=>{
      if(new Uint32Array(buffer)[0]===0) images.push(buffer.byteLength);
      return call(buffer);
    };
  });
  assert.equal(reader.sync(),0);
  const source=(id,text)=>({id,known:1,kind:'source',data:{by:'test',text}});
  const root=h.append({path:'main',parent:null,records:[source('x','first')]});
  assert.equal(reader.sync(),1);
  const fork=path=>h.append({path,parent:root,records:[
    source('y',path),{...source('route','proof'),kind:'derived',refs:['x','y']}
  ]});
  const a=fork('other'),b=fork('main');
  assert.throws(()=>reader.read(a,['route']),/pin/);
  assert.equal(reader.sync(),3);
  assert.equal(reader.sync(),3);
  assert.equal(images.length,3);
  assert.equal(images[1],images[2]);
  assert.equal(reader.indexBytes,12+5*68);
  for(const pin of [a,b,a]) assert.deepEqual(reader.read(pin,['route']),
    ['route','x','y'].map(id=>h.get(pin,id)));
  assert.throws(()=>reader.read(root,['route']),/Missing/);
  assert.deepEqual(reader.read(root,['x']),[h.get(root,'x')]);
  const image=(...words)=>Uint32Array.of(...words).buffer;
  const call=native(image(1,0,0,0,2,0x7d7b));
  // First new edit is valid. The second points beyond its own parent.
  assert.throws(()=>call(image(0,2,1,1,0,2,0x7d7b,99,2,0,2,0x7d7b)),/Invalid record/);
  assert.throws(()=>call(image(2,1)),/Invalid pin/);
  assert.equal(call(image(1,0)),'[{}]');
  call(image(0,1,1,1,0,2,0x7d7b));
  assert.equal(call(image(2,1)),'[{}]');
});
