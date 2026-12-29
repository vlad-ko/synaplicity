import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {reader} from '../src/query.mjs';
import {parse,format,normalize} from '../src/language.mjs';
import {openHistory} from '../src/sqlite.mjs';
import {examples,scope} from '../examples/catalog.mjs';

const run=reader(scope(examples));
const sql='READINGS FOR cause IN diagnosis ON main AS OF 6';
const q={dataset:'diagnosis',path:'main',asOf:6,readings:'cause'};
const ids=r=>r.rows.map(row=>row.id);

test('one read-only query in either form',()=>{
  assert.deepEqual(parse(sql.toLowerCase()+';'),q);
  assert.equal(format(q),sql);
  assert.deepEqual(run(sql),run(q));
  for(const extra of [{without:'queue'},{since:1},{readings:null},{claim:'cause'},{role:'admin'}])
    assert.throws(()=>normalize({...q,...extra}),SyntaxError);
  for(const bad of [sql.replace(' FOR',''),sql+' WITHOUT queue',sql+'; REVIEW'])
    assert.throws(()=>parse(bad),SyntaxError);
});

test('shared observations appear once and each explanation retains its own citations',()=>{
  const before=run({...q,asOf:3});
  assert.deepEqual(before.accounts,[]);
  assert.deepEqual(before.rows,[]);
  const first=run({...q,asOf:4});
  assert.deepEqual(first.accounts,[{id:'retry-load',relation:'about'}]);
  assert.doesNotMatch(JSON.stringify(first),/capacity|SRE/);
  const both=run(q);
  assert.deepEqual(ids(both),['flag','queue','delay','retry-load','capacity']);
  assert.deepEqual(both.accounts,[...first.accounts,{id:'capacity',relation:'about'}]);
  const [a,b]=both.rows.slice(-2);
  assert.deepEqual([a.by,b.by],['Developer','SRE']);
  assert.deepEqual(a.refs,['flag','queue','delay']);
  assert.deepEqual(b.refs,['queue','delay']);
  assert.equal(a.state.status,'needs-review');
  assert.equal(b.state.status,'needs-review');
  assert.deepEqual(first,run({...q,asOf:4}));
  const porch=run('READINGS FOR awake IN porch ON main AS OF 5');
  assert.deepEqual(porch.accounts,[{id:'presence',relation:'supports'},{id:'qualification',relation:'about'}]);
  assert.deepEqual(ids(porch),['ask','light','presence','timer','qualification']);
});

test('inaccessible, missing and non-claim targets fail alike, hidden inputs suppress the reading',()=>{
  const restricted=id=>reader(scope(examples,(_,key)=>key!==id));
  for(const target of ['cause','missing','flag'])
    assert.throws(()=>restricted('cause')({...q,readings:target}),/Unavailable in this view/);
  assert.throws(()=>run({...q,readings:'delay'}),/Unavailable in this view/);
  const visible=restricted('flag')(q);
  assert.deepEqual(ids(visible),['queue','delay','capacity']);
  assert.deepEqual(visible.accounts,[{id:'capacity',relation:'about'}]);
  assert.doesNotMatch(JSON.stringify(visible),/flag|retry-load|Developer/);
  assert.deepEqual(restricted('queue')(q).accounts,[]);
});

test('indirect readings keep their citations without becoming extra direct accounts',()=>{
  const records=scope(examples)('diagnosis','main').records;
  const nested={id:'nested',known:6,kind:'reading',refs:['retry-load'],
    data:{by:'Review team',text:'One possible explanation',about:'other'}};
  const host=()=>({...scope(examples)('diagnosis','main'),records:[...records,
    {id:'other',known:6,kind:'claim',data:{by:'Team',text:'Second question'}},nested]});
  const r=reader(host)({...q,readings:'other'});
  assert.deepEqual(r.accounts,[{id:'nested',relation:'about'}]);
  assert.deepEqual(ids(r),['flag','queue','delay','retry-load','nested']);
});

test('SQLite preserves the first revision as well as the later comparison',t=>{
  const dir=mkdtempSync(join(tmpdir(),'readings-'));
  t.after(()=>rmSync(dir,{recursive:true,force:true}));
  const open=()=>openHistory(join(dir,'test.db'),'diagnosis','minute');
  const {records}=scope(examples)('diagnosis','main');
  let db=open();
  const first=db.append({path:'main',parent:null,records:records.slice(0,-1)});
  const last=db.append({path:'main',parent:first,records:records.slice(-1)});
  db.close();
  db=open();
  try {
    const log=db.load();
    assert.deepEqual(log.query(first)(q).rows,run({...q,asOf:4}).rows);
    assert.deepEqual(log.query(last)(q).rows,run(q).rows);
    assert.deepEqual(log.query(last)(q).accounts,run(q).accounts);
    assert.deepEqual(log.query(last,{allow:id=>id!=='flag'})(q).rows,run(q).rows.filter(r=>['queue','delay','capacity'].includes(r.id)));
  } finally { db.close(); }
});
