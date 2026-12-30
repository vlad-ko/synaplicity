import {portable} from './records.mjs';

// Input is a validated, public JSON history. A parent always names the
// final internal edit of its commit, never a partially applied batch.
export function prepareExpansion(packet,build,twoReads=false){
  const ids=new Map(),pins=[0],rows=[null],edits=[];
  const key=id=>{
    if(!ids.has(id)) throw new Error('Unknown record');
    return ids.get(id);
  };
  for(const {parent,records} of packet.commits){
    let prev=pins[parent??0];
    if(prev===undefined||!records.length) throw new Error('Invalid commit');
    for(const row of records){
      if(!ids.has(row.id)) ids.set(row.id,ids.size);
      if(ids.size>256||rows.length>65536) throw new RangeError('Index limit');
      const refs=(row.refs??[]).map(key);
      const body=JSON.stringify(row);
      const bytes=Buffer.byteLength(body);
      edits.push(prev,key(row.id),rows.length);
      prev=rows.push({body,refs,bytes})-1;
    }
    pins.push(prev);
  }
  const words=rows.reduce((n,row)=>row?n+4+row.refs.length+Math.ceil(row.bytes/4):n,1);
  if(words>16*1024*1024) throw new RangeError('Image limit');
  const invoke=build?native(build,words,rows,edits):js(rows,edits,twoReads);
  function read(pin,keys){
    if(!Number.isSafeInteger(pin)||!pins[pin]) throw new RangeError('Invalid pin');
    if(!keys.length) return [];
    if(keys.length>256) throw new RangeError('Request limit');
    return JSON.parse(invoke(pins[pin],keys.map(key)));
  }
  read.imageBytes=4*words;
  read.indexBytes=12+68*(rows.length-1);
  return read;
}
function encode(words,rows,edits,offset=0){
  const data=new Uint32Array(words+offset);
  const bytes=Buffer.from(data.buffer);
  data[offset]=rows.length-1;
  let pos=1+offset;
  for(let i=1;i<rows.length;i++){
    const row=rows[i];
    data.set([edits[3*i-3],edits[3*i-2],row.refs.length,row.bytes,...row.refs],pos);
    pos+=4+row.refs.length;
    bytes.write(row.body,pos*4,row.bytes,'utf8');
    pos+=Math.ceil(row.bytes/4);
  }
  return data.buffer;
}
function native(build,words,rows,edits){
  const lookup=build(encode(words,rows,edits));
  return requests(lookup);
}
function requests(lookup){
  const buffers=new Map();
  return (pin,keys)=>{
    const request=buffers.get(keys.length)??new Uint32Array(keys.length+1);
    if(keys.length<=64) buffers.set(keys.length,request);
    request[0]=pin;
    request.set(keys,1);
    return lookup(request.buffer);
  };
}
function js(rows,edits,twoReads){
  const find=portable(edits);
  return (pin,keys)=>{
    const result=[], refs=new Set();
    let bytes=1;
    function append(key){
      const row=rows[find(pin,key)];
      if(!row) throw new Error('Missing record');
      bytes+=row.bytes+1;
      if(bytes>16*1024*1024) throw new RangeError('Result limit');
      result.push(row.body);
      return row;
    }
    for(const key of keys){
      const row=append(key);
      if(!twoReads) for(const ref of row.refs) refs.add(ref);
    }
    for(const ref of refs) append(ref);
    return '['+result.join(',')+']';
  };
}

// Follow one trusted, append-only JSON history. Publish each complete
// revision independently. Readers can still address old pins after a failure.
export function followExpansion(store,build){
  const ids=new Map(),pins=[0];
  let lookup,invoke,edits=0,imageBytes=4;
  function sync(){
    while(pins.length<=store.size){
      const {parent,records}=store.commit(pins.length);
      if(edits+records.length>65536) throw new RangeError('Index limit');
      let previous=pins[parent??0],words=1;
      const pending=new Map(),rows=[null],links=[];
      const key=id=>ids.get(id)??pending.get(id);
      for(const row of records){
        if(key(row.id)===undefined) pending.set(row.id,ids.size+pending.size);
        if(ids.size+pending.size>256) throw new RangeError('Index limit');
        const body=JSON.stringify(row),bytes=Buffer.byteLength(body);
        const refs=(row.refs??[]).map(key);
        words+=4+refs.length+Math.ceil(bytes/4);
        links.push(previous,key(row.id));
        previous=edits+rows.length;
        links.push(previous);
        rows.push({body,bytes,refs});
      }
      if(imageBytes+4*(words-1)>64*1024*1024) throw new RangeError('Image limit');
      const buffer=encode(words,rows,links,lookup?1:0);
      if(lookup) lookup(buffer);
      else {lookup=build(buffer);invoke=requests(lookup);}
      for(const [id,slot] of pending) ids.set(id,slot);
      edits+=records.length;
      imageBytes+=4*(words-1);
      pins.push(previous);
    }
    return pins.length-1;
  }
  function read(pin,keys){
    if(!Number.isSafeInteger(pin)||!pins[pin]) throw new RangeError('Invalid pin');
    if(!keys.length) return [];
    if(keys.length>256) throw new RangeError('Request limit');
    return JSON.parse(invoke(pins[pin],keys.map(id=>{
      if(!ids.has(id)) throw new Error('Unknown record');
      return ids.get(id);
    })));
  }
  return {sync,read,get size(){return pins.length-1;},get imageBytes(){return imageBytes;},
    get indexBytes(){return 12+68*edits;}};
}
