import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,rmSync} from 'node:fs';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {scope,examples} from '../examples/catalog.mjs';
import {history,restore} from '../src/history.mjs';
import {openHistory} from '../src/sqlite.mjs';
import {reader} from '../src/query.mjs';

const row = (id,known=3) => ({id,known,kind:'source',data:{text:id,by:'Sensor'}});
const add = (store,path,parent,...records) => store.append({path,parent,records});
function temp(t) {
  const folder = mkdtempSync(join(tmpdir(),'history-'));
  t.after(()=>rmSync(folder,{recursive:true,force:true}));
  return join(folder,'example.db');
}

test('fresh processes reproduce both clock readings and the impact of losing the witness', t=>{
  const file = temp(t);
  const run = q=>execFileSync(process.execPath,[fileURLToPath(new URL('../examples/history.mjs',import.meta.url)),file,q],
    {encoding:'utf8',stdio:['ignore','pipe','pipe']});
  run('init');
  const reference = reader(scope(examples));
  for (const q of ['IMPACT w1 IN depot ON fast-clock AS OF 45',
    'REVIEW agreement IN depot ON on-time AS OF 45','SELECT * FROM depot ON main AS OF 90',
    'SELECT * FROM depot ON fast-clock AS OF 90','SELECT * FROM depot ON main AS OF 10']) {
    const result = JSON.parse(run(q));
    assert.match(result.revision,/^depot@[234]$/);
    assert.deepEqual(result.rows,reference(q).rows);
    assert.equal(result.mode,reference(q).mode);
  }
  assert.throws(()=>run('init'));
});

test('later writes at the same time stay outside an existing branch after reload',t=>{
  const file=temp(t);
  const db=openHistory(file,'queue','minute');
  const base=add(db,'main',null,row('scan'));
  const alternate=add(db,'test',base,row('slow'));
  add(db,'main',base,row('late'));
  const child=add(db,'child',alternate,row('child',4));
  add(db,'test',alternate,row('later',4));
  db.close();
  const again=openHistory(file,'queue','minute');
  const restored=again.load();
  again.close();
  for (const store of [restored,restore(JSON.parse(JSON.stringify(restored)))]) {
    const ids=n=>store.view(n).records.map(r=>r.id);
    assert.deepEqual(ids(base),['scan']);
    assert.deepEqual(ids(store.head('main')),['scan','late']);
    assert.deepEqual(ids(child),['scan','slow','child']);
    assert.deepEqual(ids(alternate),['scan','slow']);
    assert.throws(()=>store.query(child)('SELECT * FROM queue ON child AS OF 3'),/Unavailable/);
    assert.throws(()=>store.query(child)('SELECT * FROM queue ON main AS OF 4'),/Unavailable/);
    assert.equal(store.toJSON().commits.flatMap(c=>c.records).length,5);
  }
  assert.throws(()=>openHistory(file,'queue','second'),/mismatch/);
});

test('two connections cannot advance the same tip and a failed batch leaves no residue',t=>{
  const file=temp(t);
  const a=openHistory(file,'queue','minute'),b=openHistory(file,'queue','minute');
  try {
    add(a,'main',null,row('one'));
    assert.equal(b.load().head('main'),1);
    add(a,'main',1,row('two'));
    assert.throws(()=>add(b,'main',1,row('conflict')),/Stale/);
    assert.throws(()=>add(b,'main',2,row('three'),row('one')),/duplicate/);
    assert.equal(b.load().size,2);
    assert.equal(add(b,'main',2,row('three')),3);
    assert.equal(add(a,'main',3,row('four')),4);
    assert.equal(b.load().head('main'),4);
  } finally {a.close();b.close();}
});

test('host permissions and rule versions apply on each read',()=>{
  const s=history('test','minute');
  const source=row('x');
  const rev=add(s,'main',null,source,{id:'y',kind:'derived',known:4,refs:['x'],
    data:{rule:'check-v1',by:'Reviewer',text:'Verified'}});
  source.data.text='edited';
  s.view(rev).records[0].data.text='changed';
  s.toJSON().commits[0].records[0].id='changed';
  const q='REVIEW y IN test ON main AS OF 4';
  assert.equal(s.query(rev)(q).rows[0].text,'x');
  assert.equal(s.query(rev)(q).rows[1].state.status,'needs-review');
  assert.equal(s.query(rev,{rules:new Map([['check-v1',()=>true]])})(q).rows[1].state.status,'supported');
  assert.throws(()=>s.query(rev,{allow:id=>id!=='x'})(q),/Unavailable/);
});

test('reject broken links, invalid times, unrecognized formats and foreign IDs',()=>{
  const s=history('test','minute');
  add(s,'main',null,row('first'));
  add(s,'other',1,row('foreign'));
  for(const bad of [row('early',2),row('a',1.5),row('invalid name'),{...row('z'),kind:'reading',refs:['foreign']},
    {...row('x'),data:{...row('x').data,supports:'first'}},
    {...row('x'),data:{...row('x').data,requires:['missing']}},
    {...row('x'),data:{...row('x').data,value:Infinity}}]) {
    assert.throws(()=>add(s,'main',1,row('pending'),bad));
  }
  assert.equal(s.size,2);
  assert.throws(()=>add(s,'branch',7,row('missing')));
  assert.throws(()=>restore({...s.toJSON(),format:'v2'}));
  assert.equal(add(s,'main',1,row('pending')),3);
});

test('720 sequential disclosures survive reload in order',t=>{
  const file=temp(t);
  const db=openHistory(file,'sensors','second');
  for(let i=0;i<720;i++) add(db,'main',i||null,row('sample-'+i,i));
  db.close();
  const again=openHistory(file,'sensors','second');
  const s=again.load();
  again.close();
  assert.equal(s.query(720)('SELECT id FROM sensors ON main AS OF 359').rows.length,360);
  assert.equal(s.view(720).records.at(-1).id,'sample-719');
});
