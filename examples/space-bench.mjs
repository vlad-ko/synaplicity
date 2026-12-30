import assert from 'node:assert/strict';
import {mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {performance} from 'node:perf_hooks';
import {DatabaseSync} from 'node:sqlite';
import {openSpaces} from '../src/space.mjs';

const dir = mkdtempSync(join(tmpdir(),'bench-'));
function nodes(path) {
  const db = new DatabaseSync(path,{readOnly:true});
  try { return db.prepare('SELECT count(*) AS n FROM sp_nodes').get().n; }
  finally { db.close(); }
}
function report(label,samples) {
  samples.sort((a,b)=>a-b);
  const quantile = p => samples[Math.ceil(samples.length*p)-1].toFixed(3);
  console.log(label,{samples:samples.length,medianMs:quantile(.5),p95Ms:quantile(.95)});
}

function simple() {
  const writes=[], reads=[], filtered=[];
  const dims = Array.from('cdefghi',id=>id+' RANGE(10)').join(', ');
  for (let i=0;i<101;i++) {
    const path = join(dir,'simple'+i);
    const db = openSpaces(path);
    try {
      db.execute('CREATE SPACE choices (a RANGE(100), b RANGE(100), '+dims+')');
      const t = performance.now();
      const change = db.execute('INSERT INTO choices EXCLUDE WHERE a < 50 AND b < 34');
      const u = performance.now();
      const all = db.execute('SELECT COUNT(*) FROM choices');
      const v = performance.now();
      const slice = db.execute('SELECT COUNT(*) FROM choices WHERE a = 42 AND i = 7');
      const w = performance.now();
      assert.equal(change.affected,17000000000n);
      assert.equal(all.count,83000000000n);
      assert.equal(slice.count,66000000n);
      writes.push(u-t); reads.push(v-u); filtered.push(w-v);
    } finally { db.close(); }
  }
  report('17 billion excluded, including commit',writes);
  report('stored total',reads);
  report('filtered count',filtered);
}

function order(paired) {
  const label = paired ? 'paired' : 'separated';
  const path = join(dir,label);
  const db = openSpaces(path);
  const ids = Array.from({length:10},(_,i)=>i);
  const dims = paired ? ids.flatMap(i=>['a'+i,'b'+i]) :
    [...ids.map(i=>'a'+i),...ids.map(i=>'b'+i)];
  const writes=[];
  try {
    db.execute('create space s ('+dims.map(id=>id+' range(2)').join(',')+')');
    for (const i of ids) {
      for (const x of [0,1]) {
        const start = performance.now();
        db.execute('insert into s exclude where a'+i+'='+x+' and b'+i+'='+(1-x));
        writes.push(performance.now()-start);
      }
      assert.equal(db.execute('select count(*) from s').count,2n**BigInt(19-i));
    }
  } finally { db.close(); }
  console.log(label,{nodesIncludingHistory:nodes(path),totalMs:writes.reduce((a,b)=>a+b).toFixed(3)});
}
try {
  console.log(process.version,process.platform,process.arch);
  simple(); order(true); order(false);
} finally { rmSync(dir,{recursive:true,force:true}); }
