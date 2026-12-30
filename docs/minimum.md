# Which sources would reopen this claim?

In the fictional station case, Ada has two reports. Both depend on one clock. Dee has two reports too, but one was timed independently. A count of reports hides that distinction.

From the repository root on Node.js 24, run

```sh
node --input-type=module <<'JS'
import {prepareMinimum} from './src/minimum.mjs';
import {view} from './examples/platform/case.mjs';
const find = prepareMinimum(view, 1);
console.log(find({claim:'ada'}).sets);
console.log(find({claim:'ada',fixed:['clock']}).sets);
console.log(find({claim:'dee',without:['clock']}).sets);
JS
```

Expect the clock alone, then both the gate and lift, then the broadcast alone. Nothing is written. Use [prepareClaims](prepared.md) to check a proposed change. Loss of recorded support says nothing about credibility or guilt.

## Contract and limits

Prepare one authorized snapshot. Replace it whenever access, rules, cutoff or revision change. The general reader filters records before search. Each independent route to a terminal claim requires every source under that route. Assumptions are held fixed. Readings and executable rules in the requested proof are unsupported and cause an error. Use pure host rules because preparing the snapshot invokes the reader.

The result lists the routes and their source IDs. The active IDs reflect the current withdrawals. A solution contains only additional source IDs. The caller can protect a source with fixed. The engine does not decide which sources are credible.

| Status | Meaning |
|---|---|
| minimum | All tied smallest sets are in sets. |
| already-open | The visible record supplies no remaining route. |
| protected | At least one active route cannot be broken with eligible sources. |
| budget | The search stopped. No claim of minimality or partial answer is returned. |

For this restricted dependency model, every solution must intersect each active route. Expand by one source from an unmet route at each level. Deduplicate sets and finish the first successful level to retain all ties. This is a limited form of the [query resilience question](https://db.khoury.northeastern.edu/files/pods2020-Resilience.pdf), not a general SQL solver.

The default maxStates of 4096 bounds distinct search states including the root. It does not limit elapsed time, route expansion, or memory in bytes. Twelve disjoint pairs already have 4096 tied solutions plus intermediate states. Avoid running large untrusted graphs on the UI thread.

## Reproduce

```sh
node --test tests/minimum.test.mjs
node benchmarks/minimum.mjs
```

The tests compare all five case claims at all 128 starting subsets against exhaustive enumeration. The benchmark contrasts a common clock with disjoint pairs. Its single-run times are diagnostic. State counts and complete ties are the reproducible checks.
