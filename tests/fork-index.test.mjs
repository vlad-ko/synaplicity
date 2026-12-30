import test from 'node:test';
import assert from 'node:assert/strict';
import {history,restore} from '../src/history.mjs';
import {openHistory} from '../src/sqlite.mjs';

const row=(id,refs=[])=>({id,known:1,kind:refs.length?'derived':'source',refs,data:{by:'test',text:id}});

function exercise(store) {
  const append=(path,parent,...records)=>store.append({path,parent,records});
  const root=append('main',null,row('early'));
  const a=append('a',root,row('fork-a',['early']));
  append('main',root,row('late'));
  assert.throws(()=>append('b',root,row('bad',['late'])),/premise/);
  assert.throws(()=>append('a',a,row('bad',['late'])),/premise/);
  assert.throws(()=>append('a',a,row('early')),/duplicate/);
  assert.throws(()=>append('a',a,row('pending'),row('bad',['missing'])),/premise/);
  const a2=append('a',a,row('pending'),row('late',['pending']));
  assert.throws(()=>append('a',a,row('stale')),/Stale/);
  assert.throws(()=>append('nested',a,row('bad',['pending'])),/premise/);
  const nested=append('nested',a,row('child',['early','fork-a']));
  append('a',a2,row('newer'));
  assert.throws(()=>append('nested',nested,row('bad',['newer'])),/premise/);
  append('b',root,row('fork-a'));
}
function verify(store) {
  const ids=path=>store.view(store.head(path)).records.map(r=>r.id);
  assert.deepEqual(ids('main'),['early','late']);
  assert.deepEqual(ids('a'),['early','fork-a','pending','late','newer']);
  assert.deepEqual(ids('nested'),['early','fork-a','child']);
  assert.deepEqual(ids('b'),['early','fork-a']);
  assert.throws(()=>store.append({path:'nested',parent:store.head('nested'),records:[row('x',['late'])]}),/premise/);
}
test('parent cutoffs survive sibling ID reuse, failed writes and portable restore',()=>{
  const store=history('case','step');
  exercise(store);
  verify(store);
  verify(restore(store.toJSON()));
});
test('SQLite restores the same branch boundaries after failed transactions',()=>{
  const db=openHistory(':memory:','case','step');
  try { exercise(db); verify(db.load()); } finally { db.close(); }
});
test('deep forks can reference root IDs without recursive lookup',()=>{
  const store=history('case','step');
  let parent=store.append({path:'root',parent:null,records:[row('origin')]});
  for(let i=0;i<512;i++)
    parent=store.append({path:'p'+i,parent,records:[row('v'+i,['origin'])]});
  assert.equal(store.view(parent).records.length,513);
  assert.throws(()=>store.append({path:'last',parent,records:[row('origin')]}),/duplicate/);
});
