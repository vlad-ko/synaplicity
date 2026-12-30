import test from 'node:test';
import assert from 'node:assert/strict';
import {run} from '../benchmarks/echo.mjs';

test('a popular source and a rare source give the same surviving IDs across backends',()=>{
  const {results}=run(1024,3);
  assert.equal(results.length,8);
  for(const row of results) assert.equal(row.remaining,row.without==='a'?256:960);
});
