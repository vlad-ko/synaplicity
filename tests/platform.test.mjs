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

import {prepareClaims, reader} from '../src/query.mjs';
import {view, sources} from '../examples/platform/case.mjs';

test('all 128 subsets match independently specified alibi formulas', () => {
  for (let mask=0; mask<128; mask++) {
    const omitted = sources.filter((_,i) => mask & (1<<i)).map(([id]) => id);
    const has = id => !omitted.includes(id);
    const clock = has('clock');
    assert.deepEqual(investigate(omitted).alibis.map(a => a.supported), [
      clock && (has('gate') || has('lift')), clock && has('ticket'),
      clock && has('locker'), has('call') || (clock && has('cafe')), false
    ]);
  }
});

test('prepared single removals reproduce full reader output and stay isolated', () => {
  const run = reader(() => view, {fullScan:true});
  const compare = prepareClaims(view,1);
  for (const [id] of sources) {
    const query = {dataset:'platform',path:'main',asOf:1,without:id,
      select:['id','before','after','change'],where:{field:'kind',value:'claim'}};
    assert.deepEqual(compare({without:[id]}).rows,run(query).rows);
  }
  const initial = compare();
  assert.throws(() => initial.rows[0].before.via.pop());
  assert.deepEqual(compare({without:['clock','clock']}),compare({without:['clock']}));
  assert.deepEqual(compare(),initial);
});

test('cutoff and host visibility bind every comparison', () => {
  const records = view.records.map(r => r.id === 'call' ? {...r,known:2} : r);
  const early = prepareClaims({...view,records},1);
  const hidden = prepareClaims({...view,allow:id => id !== 'call'},1);
  for (const run of [early,hidden]) {
    assert.throws(() => run({without:['call']}), /Unavailable/);
    assert.deepEqual(run({without:['clock']}).rows[3].after.via,[]);
  }
  assert.throws(() => prepareClaims(view,0));
});
