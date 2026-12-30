import test from 'node:test';
import assert from 'node:assert/strict';
import {DatabaseSync} from 'node:sqlite';
import {mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {openSpaces} from '../src/space.mjs';

function temp(t) {
  const dir = mkdtempSync(join(tmpdir(),'space-'));
  t.after(()=>rmSync(dir,{recursive:true,force:true}));
  return join(dir,'spaces.sqlite');
}

test('17 billion, preview, overlap, repetition, second connection and reopen', t=>{
  const path = temp(t);
  const a = openSpaces(path), b = openSpaces(path);
  const update = 'INSERT INTO choices EXCLUDE WHERE a < 50 AND b < 34';
  const overlap = 'INSERT INTO choices EXCLUDE WHERE a >= 25 AND a < 75 AND b >= 20 AND b < 54';
  const read = 'SELECT COUNT(*) FROM choices';
  try {
    a.execute('CREATE SPACE choices (a RANGE(100), b RANGE(100), c RANGE(10000000))');
    assert.deepEqual(b.execute('EXPLAIN IMPACT '+update),{version:0,affected:17000000000n,remaining:83000000000n});
    assert.deepEqual(a.execute(read),{version:0,count:100000000000n});
    assert.equal(a.execute(update).affected,17000000000n);
    assert.equal(b.execute(overlap).affected,13500000000n);
    assert.deepEqual(a.execute(overlap),{version:3,affected:0n,remaining:69500000000n});
  } finally { a.close(); b.close(); }
  const c = openSpaces(path);
  try {
    assert.equal(c.execute(read).count,69500000000n);
    assert.equal(c.execute(read+' AS OF VERSION 1 WHERE a = 42').count,660000000n);
    assert.equal(c.execute(read+' AS OF VERSION 0').count,100000000000n);
  } finally { c.close(); }
});

test('exact large counts and skipping an enormous empty prefix',()=>{
  const db = openSpaces();
  const run = db.execute;
  try {
    const bits = Array.from({length:100},(_,i)=>'d'+i+' range(2)');
    assert.equal(run('create space bits ('+bits.join(',')+')').count,2n**100n);
    assert.equal(run('insert into bits exclude where d1 = 1 and d42 = 0').affected,2n**98n);
    assert.equal(run('select count(*) from bits where d42=1').count,2n**99n);
    run('create space wide (a range(1000000000), b range(2))');
    run('insert into wide exclude where a<999999999 and b=1');
    assert.deepEqual(run('select * from wide where b=1 limit 1').rows,[{a:999999999,b:1}]);
    assert.equal(run('select count(*) from bits').count,3n*2n**98n);
  } finally {db.close();}
});

test('failed publish rolls back nodes and version',t=>{
  const path = temp(t);
  const db = openSpaces(path), inspect = new DatabaseSync(path);
  try {
    db.execute('create space s (a range(10))');
    const nodes = () => inspect.prepare('select count(*) n from sp_nodes').get().n;
    const initial = nodes();
    inspect.exec("CREATE TRIGGER fail BEFORE INSERT ON sp_versions BEGIN SELECT RAISE(ABORT,'injected'); END");
    assert.throws(()=>db.execute('insert into s exclude where a=1'),/injected/);
    assert.equal(nodes(),initial);
    assert.deepEqual(db.execute('select count(*) from s'),{version:0,count:10n});
    inspect.exec('DROP TRIGGER fail');
    assert.equal(db.execute('insert into s exclude where a=1').remaining,9n);
  } finally { inspect.close(); db.close(); }
});

test('reject ambiguous writes, unbounded output and invalid queries',()=>{
  const db = openSpaces();
  try {
    db.execute('CREATE SPACE t (x RANGE(3));');
    for (const sql of ['insert into t exclude','insert into t exclude where y=1',
      'insert into t exclude where x=1; select * from t','select * from t',
      'select * from t limit 1001','create space s (x range(2), X range(2))',
      'create space t (a range(1))','select count(*) from t as of version 1',
      'select count(*) from t where x=9007199254740992','create space z (x range(0))']) {
      assert.throws(()=>db.execute(sql),sql);
    }
    assert.equal(db.execute('insert into t exclude where x<1 and x>1').affected,0n);
    assert.equal(db.execute('insert into t exclude where x>=0').remaining,0n);
    assert.deepEqual(db.execute('select * from t limit 4').rows,[]);
  } finally { db.close(); }
});

test('500 exclusions compared with enumerated rows, filters and historical counts',()=>{
  let seed = 123;
  const random = n => (seed = (Math.imul(1664525,seed)+1013904223)>>>0) % n;
  const ops = {'=':(a,b)=>a===b,'<':(a,b)=>a<b,'>':(a,b)=>a>b,
    '<=':(a,b)=>a<=b,'>=':(a,b)=>a>=b};
  function filter() {
    const terms = Array.from({length:2+random(3)},()=>['abc'[random(3)],Object.keys(ops)[random(5)],random(6)]);
    return {sql:' where '+terms.map(x=>x.join(' ')).join(' and '),
      match:r=>terms.every(([key,op,value])=>ops[op](r[key],value))};
  }
  for (let trial=0;trial<25;trial++) {
    const db = openSpaces();
    const run = db.execute;
    try {
      run('create space s (a range(4), b range(5), c range(6))');
      let live = [];
      for(let a=0;a<4;a++) for(let b=0;b<5;b++) for(let c=0;c<6;c++) live.push({a,b,c});
      const history = [live];
      for(let i=1;i<=20;i++) {
        const f = filter(), sql = 'insert into s exclude'+f.sql;
        const after = live.filter(r=>!f.match(r));
        const delta = {affected:BigInt(live.length-after.length),remaining:BigInt(after.length)};
        assert.deepEqual(run('explain impact '+sql),{version:i-1,...delta});
        assert.deepEqual(run(sql),{version:i,...delta});
        history.push(after);
        live = after;
        assert.deepEqual(run('select * from s limit 120').rows,live);
        const g=filter(), v=random(i+1), expected=history[v].filter(g.match);
        const from=' from s as of version '+v+g.sql;
        assert.equal(run('select count(*)'+from).count,BigInt(expected.length));
        assert.deepEqual(run('select *'+from+' limit 5').rows,expected.slice(0,5));
      }
    } finally {db.close();}
  }
});
