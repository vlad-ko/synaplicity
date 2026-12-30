import {performance} from 'node:perf_hooks';
import assert from 'node:assert/strict';
import {prepareClaims, reader} from '../src/query.mjs';
import {view, sources} from '../examples/platform/case.mjs';

const run = reader(() => view);
const prepared = prepareClaims(view,1);
const requests = sources.map(([without]) => ({dataset:'platform',path:'main',asOf:1,
  select:['id','before','after','change'],where:{field:'kind',value:'claim'},without}));
const ordinary = i => run(requests[i]).rows;
const warm = i => prepared({without:[requests[i].without]}).rows;
const cold = i => prepareClaims(view,1)({without:[requests[i].without]}).rows;
for (let i=0;i<requests.length;i++) {
  assert.deepEqual(warm(i),ordinary(i));
  assert.deepEqual(cold(i),ordinary(i));
}
console.log(process.version, process.platform, process.arch, view.records.length,'records');
for (const fn of [ordinary,cold,warm]) {
  const samples = [];
  let changes = 0;
  for (let n=0;n<23100;n++) {
    const index = n % requests.length;
    const start = performance.now();
    const result = fn(index);
    const elapsed = (performance.now()-start)*1000;
    if (n>=2100) samples.push(elapsed);
    changes += result.filter(row => row.change !== 'unchanged').length;
  }
  samples.sort((a,b) => a-b);
  console.log(fn.name,'p50/p95/p99 µs',...[.5,.95,.99].map(q =>
    samples[Math.ceil(samples.length*q)-1].toFixed(2)), 'checksum',changes);
}
