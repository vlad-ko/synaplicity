import {DatabaseSync} from 'node:sqlite';
import {mkdtempSync,writeFileSync,readFileSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {performance} from 'node:perf_hooks';
import assert from 'node:assert/strict';
import {direct,relational,synaplicity} from './methods.mjs';

let seed=Number(process.argv[2]??42);
const random=n=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)>>>8)%n;
const dir=mkdtempSync(join(tmpdir(),'portable-'));
const row=(id,known,kind,data={},refs)=>({id,known,kind,data:{text:id,by:'fixture',...data},...(refs?{refs}:{})});

function fixture(domain,n) {
  const [name,common,backup,depth]=domain;
  const root=[row('claim',1,'claim'),row(common,1,'source'),row(backup,1,'source'),
    row('private',1,'source')];
  const specs=[];
  function route(batch,id,step,leaves,layers) {
    specs.push({id,leaves,step});
    let refs=leaves;
    for (let j=0;j<layers;j++) {
      const mid=id+'-link'+j;
      batch.push(row(mid,step,'derived',{},refs));
      refs=[mid];
    }
    batch.push(row(id,step,'derived',{supports:'claim'},refs));
  }
  for(let i=0;i<n;i++){
    const src='s'+i;
    root.push(row(src,1,'source'));
    route(root,'r'+i,1,[src,common,...(random(3)?[]:['private'])],random(depth));
  }
  route(root,'independent',1,[backup],0);
  const fork=[row('check',2,'source')];
  route(fork,'extra',2,['check','s0'],depth);
  const notice={...row('notice',3,'source',{retracts:backup}),occurred:1};
  const batches=[{path:'main',parent:null,records:root},
    {path:'whatif',parent:1,records:fork},
    {path:'main',parent:1,records:[notice]},
    {path:'main',parent:3,records:[row('restore',4,'source',{retracts:'notice'})]}];
  const questions=[];
  for(const [pin,at] of [[1,1],[2,2],[3,2],[3,3],[4,3],[4,4],[1,1]])
    for(const hide of ['none','private'])
      for(const omit of [[],[common],[backup],['s'+random(n)],[common,backup]])
        questions.push({pin,at,hide,omit});
  // Directly specify the visible leaves of each route from the scenario.
  const expected=questions.map(({pin,at,hide,omit})=>specs.filter(s=>
    (s.step===1 || pin===2) && s.leaves.every(id=>id!==hide && !omit.includes(id)
    && !(id===backup && pin>=3 && at===3))).map(s=>s.id).sort());
  return {name,batches,questions,expected};
}

function store(batches,source){
  const path=join(dir,source);
  if(source==='lines'){
    writeFileSync(path,batches.map(b=>JSON.stringify(b)).join('\n'));
    return ()=>readFileSync(path,'utf8').split('\n').map(s=>JSON.parse(s));
  }
  const db=new DatabaseSync(path);
  db.exec('DROP TABLE IF EXISTS events; CREATE TABLE events(revision INTEGER PRIMARY KEY, body TEXT)');
  const put=db.prepare('INSERT INTO events VALUES(?,?)');
  batches.forEach((b,i)=>put.run(i+1,JSON.stringify(b)));
  db.close();
  return ()=>{
    const opened=new DatabaseSync(path,{readOnly:true});
    try {return opened.prepare('SELECT body FROM events ORDER BY revision').all().map(r=>JSON.parse(r.body))}
    finally {opened.close()}
  };
}

function trial(domain,n,source){
  const {name,batches,questions,expected}=fixture(domain,n);
  const manifest=batches.map(b=>b.records.map(r=>r.id));
  const load=store(batches,source);
  // Host check for missing records. It cannot detect a changed payload with the same ID.
  const complete=data=>JSON.stringify(data.map(b=>b.records.map(r=>r.id)))===JSON.stringify(manifest);
  const methods=[direct,relational,synaplicity];
  for(let round=0;round<3;round++){
    for(const method of methods){
      const start=performance.now(), data=load();
      assert(complete(data));
      const ready=performance.now(), reader=method(data), built=performance.now();
      const results=questions.map(reader.read);
      const end=performance.now();
      reader.close?.();
      assert.deepEqual(results,expected);
      console.log(JSON.stringify({name,n,source,round,method:method.name,questions:results.length,
        load:ready-start,build:built-ready,read:end-built,total:end-start}));
    }
    methods.push(methods.shift());
  }
  const broken=load().slice(0,2);
  assert(!complete(broken));
  // Negative control. Silently substituting the last main revision available.
  const q={pin:3,at:3,hide:'none',omit:[domain[1]]};
  for(const method of methods){
    const reader=method(broken);
    assert.deepEqual(reader.read({...q,pin:1}),['independent']);
    reader.close?.();
    const full=method(batches);
    assert.deepEqual(full.read(q),[]);
    full.close?.();
  }
}

try {
  for(const domain of [['checkout','collector','probe',1],['dialogue','transcript','witness',4]])
    for(const n of (process.argv[3]==='smoke'?[4]:[8,128,1024])){
      const start=seed;
      for(const source of ['lines','sqlite']){
        seed=start;
        trial(domain,n,source);
      }
    }
} finally {rmSync(dir,{recursive:true,force:true})}
