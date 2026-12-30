// Fixed in-memory corpus. Two equal chains diverge at a shared root.
// Commit order is preorder here, so SQLite can use the known subtree ends.
import {DatabaseSync} from 'node:sqlite';
import {history} from '../src/history.mjs';
import assert from 'node:assert/strict';
import {performance} from 'node:perf_hooks';

const depth=Number(process.argv[2]??2048);
assert.ok(Number.isInteger(depth)&&depth>=2&&depth<=8192);
const last=1+2*depth;
const rows=Array.from({length:last},(_,i)=>({
  id:i?'r'+((i-1)%depth+1):'root',kind:'source',known:1,data:{by:'desk',text:String(i+1)}
}));
const heap=()=>{global.gc();return process.memoryUsage().heapUsed;};
const before=heap();
let t=performance.now();
const h=history('trace','step');
for(let i=0;i<last;i++) h.append({path:'p'+(i+1),parent:i===depth+1?1:i||null,records:[rows[i]]});
const buildMs=performance.now()-t;
const loaded=heap();
t=performance.now();
const prepared=h.prepareGet();
const prepareMs=performance.now()-t;
const extraHeap=heap()-loaded;
t=performance.now();
const db=new DatabaseSync(':memory:');
db.exec('CREATE TABLE records(id TEXT, first INTEGER, last INTEGER, body TEXT, PRIMARY KEY(id,first)) WITHOUT ROWID');
const insert=db.prepare('INSERT INTO records VALUES(?,?,?,?)');
db.exec('BEGIN');
for(let i=0;i<last;i++) insert.run(rows[i].id,i+1,i&&i<=depth?depth+1:last,JSON.stringify(rows[i]));
db.exec('COMMIT');
const query=db.prepare('SELECT body,last FROM records WHERE id=? AND first<=? ORDER BY first DESC LIMIT 1');
const sqlMs=performance.now()-t;
const sqlite=(pin,id)=>{
  const hit=query.get(id,pin);
  return hit && hit.last>=pin ? JSON.parse(hit.body) : null;
};
const sqlBytes=db.prepare('SELECT page_size*page_count AS bytes FROM pragma_page_size,pragma_page_count').get().bytes;
const readers=[h.get,prepared,sqlite];
const output={depth,buildMs,heap:loaded-before,prepareMs,extraHeap,sqlMs,sqlBytes};
for(const mode of ['mixed','tip','root']){
  const probes=Array.from({length:1024},(_,i)=>{
    const step=1+(i*137)%depth, offset=(i%2)*depth;
    const pin=1+offset+step;
    const key=mode==='root'?0:mode==='tip'?step:[0,step,Math.ceil(step/2),step+1][Math.floor(i/2)%4];
    return [pin,key?'r'+key:'root',key>step?null:rows[key?offset+key:0]];
  });
  const times=readers.map(()=>[]);
  for(const read of readers) for(const [pin,id,row] of probes) assert.deepEqual(read(pin,id),row);
  for(let round=0;round<14;round++) for(let i=0;i<3;i++){
    const k=(i+round)%3,read=readers[k];
    let hits=0;
    const start=performance.now();
    for(const [pin,id] of probes) if(read(pin,id)) hits++;
    const us=(performance.now()-start)*1000/probes.length;
    assert.equal(hits,probes.filter(p=>p[2]).length);
    if(round>=3) times[k].push(us);
  }
  output[mode]=times.map(a=>a.sort((a,b)=>a-b)[5]);
}
db.close();
console.log(JSON.stringify(output));
