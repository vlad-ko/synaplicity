import {test} from 'node:test';
import assert from 'node:assert/strict';
import {openMemory,openBackend} from '../src/backend.mjs';
import {openHistory} from '../src/sqlite.mjs';

const row=(id,extra={})=>({id,kind:'source',known:1,data:{by:'desk',text:id,...extra}});
for(const [name,open] of [['volatile',openMemory],['sqlite',(...args)=>openHistory(':memory:',...args)]]){
  test(name+' preserves forks, corrections and detached reads through the same API',()=>{
    const db=open('case','step');
    try {
      const append=(parent,path,...records)=>db.append({path,parent,records});
      const root=append(null,'main',row('report'));
      const copy=db.load();
      const alt=append(root,'other',row('extra'));
      const update=append(root,'main',row('notice',{retracts:'report'}));
      assert.throws(()=>append(root,'main',row('stale')),/Stale/);
      assert.throws(()=>append(alt,'other',row('partial'),row('report')),/duplicate/);
      const tip=append(alt,'other',row('partial'));
      assert.equal(tip,4);
      const h=db.load();
      assert.equal(copy.size,1);
      assert.deepEqual(h.withdrawals(update,1),['report']);
      assert.deepEqual(h.withdrawals(tip,1),[]);
      assert.equal(h.diff(update,tip).common,root);
      assert.equal(h.prepareGet()(tip,'notice'),null);
      copy.append({path:'main',parent:root,records:[row('local')]});
      assert.equal(db.load().get(update,'local'),null);
    } finally {db.close();}
  });
}
test('publication failure discards speculative state before the next append',()=>{
  let fail=true;
  const log=[];
  const db=openBackend({
    transaction(work){
      const result=work();
      if(fail){log.pop();fail=false;throw new Error('failed publish');}
      return result;
    },
    scan(after,visit){log.slice(after).forEach(([n,r])=>visit(n,r));},
    insert(n,r){log.push([n,r]);},
    close(){}
  },'case','step');
  const root={path:'main',parent:null,records:[row('root')]};
  assert.throws(()=>db.append(root),/failed publish/);
  assert.equal(db.load().size,0);
  assert.equal(db.append(root),1);
  log.push([3,root]);
  assert.throws(()=>db.load(),/Missing history revision/);
});

import {mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
test('file drivers refresh the head under lock and recover after reopening',()=>{
  const dir=mkdtempSync(join(tmpdir(),'history-'));
  const open=()=>openHistory(join(dir,'state.db'),'case','step');
  const a=open(), b=open();
  try {
    const parent=a.append({path:'main',parent:null,records:[row('root')]});
    b.append({path:'main',parent,records:[row('notice',{retracts:'root'})]});
    assert.throws(()=>a.append({path:'main',parent,records:[row('stale')]}),/Stale/);
    a.append({path:'fork',parent,records:[row('fork')]});
  } finally {a.close(); b.close();}
  const c=open();
  try {
    const h=c.load();
    assert.equal(h.size,3);
    assert.deepEqual(h.withdrawals(2,1),['root']);
    assert.deepEqual(h.withdrawals(3,1),[]);
  } finally {c.close();rmSync(dir,{recursive:true,force:true});}
});
