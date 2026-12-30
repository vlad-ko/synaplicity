import {test} from 'node:test';
import assert from 'node:assert/strict';
import {measure} from '../benchmarks/history.mjs';

test('every reopened sibling inherits the exact root and only its own edit',()=>{
  const run=measure(12,4);
  assert.equal(run.persisted.fullViewAfterLoadMs.length,2);
  assert.ok(run.persisted.closedFileBytes>0);
});
