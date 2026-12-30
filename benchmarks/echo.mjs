// Same question, same IDs. Compare one-hop attribution with a prepared
// evidence graph. A surviving report is not an independent confirmation.
import {DatabaseSync} from 'node:sqlite';
import {performance} from 'node:perf_hooks';
import {pathToFileURL} from 'node:url';
import {prepareClaims} from '../src/query.mjs';
import assert from 'node:assert/strict';

export function run(n, samples=100) {
  const db=new DatabaseSync(':memory:');
  try {
    const reports=Array.from({length:n},(_,i)=>({
      id:'r'+i, source:i%16<12?'a':i%16<15?'b':'c'
    }));
    const record=(kind,id,refs=[],supports)=>({kind,id,refs,known:1,data:{by:'demo',text:id,supports}});
    const view={revision:'echo-1',start:1,allow:()=>true,rules:new Map(),records:[
      record('claim','story'),...['a','b','c'].map(id=>record('source',id)),
      ...reports.map(r=>record('derived',r.id,[r.source],'story'))
    ]};
    const setup={};
    function build(name,fn) {
      const start=performance.now();
      const value=fn();
      setup[name]=+(performance.now()-start).toFixed(3);
      return value;
    }
    const groups=build('node',()=>Object.groupBy(reports,r=>r.source));
    const statements=build('sqlite',()=>{
      db.exec('CREATE TABLE report (id TEXT PRIMARY KEY, source TEXT NOT NULL); BEGIN');
      const insert=db.prepare('INSERT INTO report VALUES (?,?)');
      for (const {id,source} of reports) insert.run(id,source);
      db.exec('COMMIT; CREATE INDEX by_source ON report(source,id)');
      const select=db.prepare('SELECT id FROM report WHERE source IN (?,?)');
      select.setReturnArrays(true);
      return {select,count:db.prepare('SELECT COUNT(*) AS n FROM report WHERE source IN (?,?)')};
    });
    const compare=build('synaplicity',()=>prepareClaims(view,1));
    const results=[];
    for (const without of ['a','c']) {
      const keep=['a','b','c'].filter(id=>id!==without);
      const expected=reports.filter(r=>r.source!==without).map(r=>r.id).sort();
      const methods={
        node:()=>groups[keep[0]].concat(groups[keep[1]]).map(r=>r.id),
        sqlite:()=>statements.select.all(...keep).map(row=>row[0]),
        synaplicity:()=>compare({without:[without]}).rows[0].after.via,
        // Diagnostic only. This transfers a scalar instead of the IDs.
        sqliteCount:()=>statements.count.get(...keep).n
      };
      const names=Object.keys(methods);
      const times=names.map(()=>[]);
      for (let round=-12; round<samples; round++) {
        for (let k=0;k<names.length;k++) {
          const i=(round+12+k)%names.length;
          const fn=methods[names[i]];
          const start=performance.now();
          const result=fn();
          const elapsed=performance.now()-start;
          if (round>=0) times[i].push(elapsed);
          if (names[i]==='sqliteCount') assert.equal(result,expected.length);
          else if (round===-12 || round===samples-1) assert.deepEqual([...result].sort(),expected);
          else assert.equal(result.length,expected.length);
        }
      }
      for (const [i,method] of names.entries()) {
        const sorted=times[i].sort((a,b)=>a-b);
        const percentile=q=>+sorted[Math.ceil(samples*q)-1].toFixed(4);
        results.push({without,remaining:expected.length,method,p50:percentile(.5),p95:percentile(.95)});
      }
    }
    return {n,samples,setup,results};
  } finally {db.close();}
}

if (process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  console.log(process.version, process.versions.sqlite,process.platform,process.arch,'milliseconds');
  for(const n of [1024,8192,65536]) {
    const {setup,results}=run(n);
    console.log(n,'reports, setup',setup);
    console.table(results);
  }
}
