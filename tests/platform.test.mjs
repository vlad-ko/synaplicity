import test from 'node:test';
import assert from 'node:assert/strict';
import {investigate} from '../examples/platform/case.mjs';

const open = source => investigate(source).alibis.filter(a => !a.supported).map(a => a.name);

test('one clock, five dependent reports, three reopened alibis', () => {
  const initial = investigate();
  assert.deepEqual(open(), ['Eli']);
  assert.deepEqual(open('clock'), ['Ada','Ben','Cy','Eli']);
  const dee = investigate('clock').alibis.find(a => a.name === 'Dee');
  assert.deepEqual(dee.routes, ['call']);
  assert.equal(dee.change, 'fewer-routes');
  assert.deepEqual(investigate(), initial);
});

test('individual challenges keep independent routes and never stack', () => {
  for (const id of ['gate','lift','call','cafe']) assert.deepEqual(open(id), ['Eli']);
  assert.deepEqual(open('ticket'), ['Ben','Eli']);
  assert.deepEqual(open('locker'), ['Cy','Eli']);
  assert.throws(() => investigate('ada'), RangeError);
});
