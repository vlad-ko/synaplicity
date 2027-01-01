// Node 24. Public, invented records. All readers can see every record.
import assert from 'node:assert/strict';
import {mkdtempSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {openMemory} from '../src/backend.mjs';
import {openHistory} from '../src/sqlite.mjs';
import {prepareClaims} from '../src/query.mjs';

// A direct implementation is sufficient for a single supplied snapshot.
function direct(routes, omitted) {
  return routes.filter(r => r.refs.every(id => !omitted.includes(id)))
    .map(r => r.id).sort();
}

const cases = [
  ['station', 'Dee was elsewhere', 'clock', 'camera', 'interview', 'broadcast was recorded earlier'],
  ['checkout', 'Checkout was unavailable', 'collector', 'trace', 'probe', 'probe hit staging']
];

function scenario([dataset, claim, shared, report, independent, correction]) {
  const record = (id, kind, known, text, extra = {}) =>
    ({id, kind, known, data: {by: dataset, text, ...extra}});
  const route = (id, known, refs) =>
    ({...record(id, 'derived', known, claim, {supports: 'claim'}), refs});
  const routes = [route('primary', 1, [shared, report]), route('backup', 1, [independent])];
  const hypothetical = route('alternate', 2, [report, 'check']);
  const batches = [
    {path: 'main', parent: null, records: [
      record('claim', 'claim', 1, claim),
      ...[shared, report, independent].map(id => record(id, 'source', 1, id)),
      ...routes
    ]},
    {path: 'review', parent: 1, records: [
      record('check', 'assumption', 2, 'Suppose an independent check validates the report'),
      hypothetical
    ]},
    {path: 'main', parent: 1, records: [
      record('notice', 'source', 3, correction, {retracts: independent})
    ]}
  ];
  // Independent expectations use explicit snapshots. The engine gets only the pin,
  // disclosure cutoff and temporary omissions. Repeat the first read after all edits.
  const reads = [
    [1, 1, [], routes, []],
    [1, 1, [shared], routes, []],
    [2, 2, [shared], [...routes, hypothetical], []],
    [3, 2, [shared], routes, []],
    [3, 3, [shared], routes, [independent]],
    [3, 3, [], routes, [independent]],
    [1, 1, [], routes, []]
  ];
  function inspect(file) {
    return reads.map(([pin, at, temporary, baseline, withdrawn]) => {
      const without = [...new Set([...file.withdrawals(pin, at), ...temporary])];
      const compare = prepareClaims(file.view(pin), at);
      const result = compare({without}).rows.find(r => r.id === 'claim').after;
      const expected = direct(baseline, [...withdrawn, ...temporary]);
      assert.deepEqual([...result.via].sort(), expected);
      assert.equal(result.status, expected.length ? 'supported' : 'unsupported');
      return [pin, at, temporary.join() || '-', result.status, expected.join(',') || '-'];
    });
  }
  return {dataset, batches, inspect};
}

const dir = mkdtempSync(join(tmpdir(), 'synaplicity-'));
try {
  for (const data of cases) {
    const {dataset, batches, inspect} = scenario(data);
    const memory = openMemory(dataset, 'step');
    const disk = () => openHistory(join(dir, dataset + '.db'), dataset, 'step');
    const db = disk();
    let expected;
    try {
      for (const batch of batches) {
        assert.equal(memory.append(batch), db.append(batch));
      }
      expected = inspect(memory.load());
    } finally {
      memory.close();
      db.close();
    }
    const reopened = disk();
    try {
      assert.deepEqual(inspect(reopened.load()), expected);
      console.log(dataset, '· revision / step / temporarily omitted / status / routes');
      for (const row of expected) console.log(row.join(' '));
    } finally {
      reopened.close();
    }
  }
} finally {
  rmSync(dir, {recursive: true, force: true});
}
