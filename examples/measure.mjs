// Run with node --expose-gc examples/measure.mjs. Heap deltas are noisy.
import {reader} from '../src/query.mjs';
import {examples,scope} from './catalog.mjs';

const query = reader(scope(examples));
const bytes = result => Buffer.byteLength(JSON.stringify(result),'utf8');
const results = [
  'IMPACT w1 IN depot ON fast-clock AS OF 45',
  'SELECT id, change FROM depot ON fast-clock AS OF 45 WITHOUT w1',
  "SELECT id, change FROM depot ON fast-clock AS OF 45 WITHOUT w1 WHERE change = 'lost'"
];
for (const text of results) console.log(bytes(query(text)), 'bytes', text);

// Model two hours with a fictional turn every ten seconds. Each turn
// contributes one source and one annotation pointing to the preceding pair.
const records = [];
for (let n = 1; n <= 720; n++) {
  records.push({id:'t'+n,known:n,kind:'source',data:{text:'Fictional turn '+n,by:'Speaker'}});
  records.push({id:'r'+n,known:n,kind:'reading',refs:n===1 ? ['t1'] : ['t'+(n-1),'t'+n],
    data:{text:'Check this exchange',by:'Reader'}});
}
const session = reader((dataset,path) => {
  if (dataset !== 'sample' || path !== 'main') return null;
  return {revision:'example',start:0,unit:'turn',mode:'record',
    records,allow:()=>true,rules:new Map()};
});
const tests = [
  'IMPACT t360 IN sample ON main AS OF 720',
  'SELECT id, change FROM sample ON main AS OF 720 WITHOUT t360',
  "SELECT id, change FROM sample ON main AS OF 720 WITHOUT t360 WHERE change = 'review'"
];
for (const text of tests) {
  for (let i=0;i<5;i++) session(text);
  global.gc?.();
  const start = process.memoryUsage().heapUsed;
  const result = session(text);
  const delta = process.memoryUsage().heapUsed - start;
  console.log(JSON.stringify({text,rows:result.rows.length,bytes:bytes(result),
    heapChangeDuringQuery:delta}));
}
