// One writer. No inference, prepared claims or rendering. Timings are
// descriptive. Run each size in a fresh process with --expose-gc.
import {history} from '../src/history.mjs';
import {openHistory} from '../src/sqlite.mjs';
import {performance} from 'node:perf_hooks';
import {tmpdir,cpus} from 'node:os';
import {mkdtempSync,rmSync,statSync} from 'node:fs';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';

const row=(id,known)=>({id,known,kind:'source',data:{by:'fixture',text:id}});
const timed=fn=>{
  const start=performance.now();
  const value=fn();
  return [value,performance.now()-start];
};
const stats=values=>{
  const sorted=values.slice().sort((a,b)=>a-b);
  return [0.5,0.95].map(q=>+sorted[Math.ceil(q*sorted.length)-1].toFixed(3));
};
const heap=()=>{global.gc?.();return process.memoryUsage().heapUsed;};

export function measure(size, forks) {
  const dir=mkdtempSync(join(tmpdir(),'syn-history-'));
  const file=join(dir,'history.db');
  const root={path:'main',parent:null,records:Array.from({length:size},(_,i)=>row('base-'+i,1))};
  const changes=Array.from({length:forks},(_,i)=>({
    path:'alt-'+i,parent:1,records:[row('edit-'+i,2)]
  }));
  function fill(store, onRoot=()=>{}) {
    assert.equal(store.append(root),1);
    onRoot();
    const times=[], before=heap();
    for (const [i,change] of changes.entries()) {
      const [revision,ms]=timed(()=>store.append(change));
      assert.equal(revision,i+2);
      times.push(ms);
    }
    const growth=heap()-before;
    return {forkMs:stats(times),heapDeltaBytes:global.gc?growth:null};
  }
  function validateAndRead(store) {
    assert.equal(store.size,forks+1);
    assert.equal(store.head('main'),1);
    assert.deepEqual(store.view(1).records,root.records);
    const times=[];
    for (const [i,change] of changes.entries()) {
      const rev=store.head(change.path);
      assert.deepEqual(store.commit(rev),change);
      const [snapshot,ms]=timed(()=>store.view(rev));
      times.push(ms);
      assert.equal(snapshot.records.length,size+1);
      assert.deepEqual(snapshot.records.at(-1),change.records[0]);
      assert.deepEqual(snapshot.records.slice(0,-1),root.records);
    }
    return stats(times);
  }
  let db;
  try {
    const memory=history('bench','step');
    const inMemory=fill(memory);
    inMemory.fullViewMs=validateAndRead(memory);
    db=openHistory(file,'bench','step');
    let rootBytes;
    const persisted=fill(db,()=>{ rootBytes=statSync(file).size; });
    persisted.rootFileBytes=rootBytes;
    db.close();
    db=undefined;
    persisted.closedFileBytes=statSync(file).size;
    const [restored,ms]=timed(()=>{
      db=openHistory(file,'bench','step');
      return db.load();
    });
    persisted.reopenAndLoadMs=+ms.toFixed(3);
    persisted.fullViewAfterLoadMs=validateAndRead(restored);
    return {size,forks,inMemory,persisted};
  } finally {
    db?.close();
    rmSync(dir,{recursive:true,force:true});
  }
}

if (process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  const [size=1000,forks=64]=process.argv.slice(2).map(Number);
  if (![size,forks].every(x=>Number.isSafeInteger(x)&&x>0)) throw new Error('Use positive integers');
  console.log(process.version,process.versions.sqlite,process.platform,process.arch,cpus()[0]?.model);
  console.log(JSON.stringify(measure(size,forks)));
}
