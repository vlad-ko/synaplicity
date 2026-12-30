# Compare assumptions on one view

Try the fictional case with Node.js 24 from the repository root.

```sh
node --input-type=module <<'JS'
import {prepareClaims} from './src/query.mjs';
import {view} from './examples/platform/case.mjs';

const compare = prepareClaims(view, 1);
for (const without of [['clock'], ['clock','call'], []]) {
  const answer = compare({without});
  console.log(without, answer.rows.filter(r => r.after.status === 'supported').map(r => r.id));
}
JS
```

Expect Dee, then nobody, then Ada, Ben, Cy and Dee. Eli starts without a recorded alibi. That establishes nothing about guilt.

## Contract

Prepare one [authorized host view](host.md) at one cutoff. The handle captures the visible graph and original results. Discard it when permissions, dataset, path, cutoff, revision or rules change. Never share it across users. Rules must be pure with immutable inputs. Access control belongs to the host.

Each call starts from the original state. Only visible sources can be withdrawn. Duplicates count once. The result carries revision, cutoff, omitted IDs and all visible claims with before, after and change fields. Treat states as immutable. Keep the source records to explain route IDs. Temporary withdrawals never write corrections.

When each derived record needs all its inputs and there are no readings or custom rules, the engine indexes outgoing edges. It walks affected paths and checks the surviving support for every claim. Otherwise it scans the saved dependency order and reevaluates affected rows. See the [withdrawal study](withdrawal.md) for costs and counterexamples. Keep using the general reader for text queries and timelines.

## Reproduce the benchmark

```sh
node --test tests/platform.test.mjs
node benchmarks/platform.mjs
```

The benchmark verifies matching claim rows before timing seven single withdrawals in rotation over 18 records. Ordinary runs the general reader. Cold builds a handle for each request. Warm reuses a handle. Each series drops 2,100 warmups before timing 21,000 calls. Compare p50, p95 and p99 on the same machine. This measures in-process evaluation only. Storage, rendering, contention, network and larger graphs need separate measurements.
