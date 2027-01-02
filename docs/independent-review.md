# Independent architecture review · 30 December 2026

This brief preserves the questions and pinned versions used in the original review. For subsequent decisions and corrections, see the [decision history](../CHANGELOG.md).

**For Claude or another independent reviewer.** Review only. Leave both repositories unchanged. The decision is where to invest the next month of engineering time. A recommendation to narrow, replace or stop the work is welcome.

| Review target | Frozen source |
|---|---|
| Synaplicity through PR #40 | [bb053da5882a](https://github.com/vlad-ko/synaplicity/tree/bb053da5882a6367026a09e45448e0cf55d4ea8a) |
| Unspoken Geometry through PR #42 | [a529d2601c11](https://github.com/vlad-ko/unspoken-geometry/tree/a529d2601c118f8945e4cd071d18323fa5ae2396774c19d49090f7fa119348b5) |

Review the revised [documentation](README.md) alongside the pinned code. Keep the guides open in your browser when checking out the earlier revisions below. Those revisions contain the implementation under review, while the guides arrived later. The [live investigation](https://unspoken-geometry.vercel.app/) may change.

## First pass · Does a developer need this?

Before reading our conclusions or timing tables, try the investigation and inspect [its case module](https://github.com/vlad-ko/unspoken-geometry/blob/a529d2601c118f8945e4cd071d18323fa5ae2396774c19d49090f7fa119348b5/public/platform/case.mjs). In your own words, describe the job a developer is trying to do and the smallest solution you would reach for today. Name one plausible user outside this demo. If you cannot identify one, explain why.

The product hypothesis is that a developer can start from any saved state, explore alternatives, correct a report and retrieve exactly what was visible on each path through a familiar interface. Synaplicity supplies storage and retrieval. An optional evaluator follows dependencies supplied by the application. The application or an intelligence layer decides which changes matter and what they mean.

1. Trace one user action to the engine and back. Which behavior would be hard to replace with ordinary SQLite and a few functions? Distinguish an import dependency from a capability that earns adoption.
2. Sketch the strongest simpler replacement. Include its schema or API, correction behavior, data retained, failure modes and maintenance burden. Compare equivalent guarantees. Give the alternative credit wherever it wins.
3. Judge “Ridiculously fast. Intimately familiar.” separately. What would a new developer have to learn, which operation actually needs speed, and where would they notice it? Is the gap in storage, an evaluation library, developer experience, or nowhere?

Write down your initial verdict before continuing.

**Check the first five minutes.** Follow the [project overview](../README.md) and [walkthrough](walkthrough.md) as a new developer. Can you explain why restoring the clock leaves a saved withdrawal in force? Where did you have to guess, follow a stale link or reach for the implementation? Identify the first sentence or missing example that cost you time.

## Second pass · Try to disprove the design

**Follow a correction.** Select Dee and set aside the station clock. Open the studio update, then return to the earlier report. Restore the clock and repeat. Try the update with the broadcast already set aside. Set the clock aside again to reveal Ben’s alternate timestamp, then switch it on and off. Predict which routes should survive before inspecting the response. Check that original evidence, saved corrections, hypothetical assumptions and temporary choices remain distinguishable.

**Audit the boundaries.** Follow [the client tests](https://github.com/vlad-ko/unspoken-geometry/blob/a529d2601c118f8945e4cd071d18323fa5ae2396774c19d49090f7fa119348b5/tests/platform.test.mjs), [history](../src/history.mjs), [query evaluation](../src/query.mjs), [minimum search](../src/minimum.mjs), [backend](../src/backend.mjs) and [SQLite driver](../src/sqlite.mjs). The browser uses four vendored portable modules. Their bytes match history, query, minimum and language at these pins. The native code runs in experiments. The browser rebuilds a fictional case in memory. A URL restores choices. No production durability follows from the demo.

- Find a minimal counterexample involving a late parent write, a sibling reusing an ID, a reversal of a withdrawal or reopening after a failed write. Can a caller accidentally mix different revisions or forget to apply exclusions?
- Trace visibility and disclosure separately from raw trusted reads. Could counts, routes or errors disclose information if this were used with restricted records? Identify exactly what the host must enforce.
- Decide which guarantees survive a different driver. Inspect [backend tests](../tests/backend.test.mjs) and [revision tests](../tests/revisions.test.mjs). Distinguish orderly reopen from crash recovery.
- Evaluate native ownership of data and execution. What remains in JS? Challenge the 256-key prototype, serialized payloads, allocation limits and rollback behavior in [the adapter](../experiments/native/expand.mjs) and [C++ implementation](../experiments/native/expand.cpp).

## Performance audit

Read the harnesses before the reports. Keep three workloads separate.

| Workload | Primary evidence | Question |
|---|---|---|
| Fixed historical reads | [Indexed SQLite comparison](../benchmarks/revisions.mjs) | Are setup, returned values, materialization and durability comparable? |
| Actual evidence inspector | [Replay](../experiments/native/inspection.mjs) | Does the gain come from native execution, fewer crossings or preparing JSON? Check the two-read control. |
| Growing histories | [Harness](../experiments/native/growth.mjs) and [raw observations](../experiments/native/growth-linux.jsonl) | Does the ranking survive a stronger incremental JS baseline, wider branches and realistic payloads? |

The growth file has one environment record and 48 worker observations. Group by method and reads per correction, then compare paired rounds, ranges and medians. These are whole-trace times on an OpenAI-hosted workspace. The synthetic trace uses eight branches and 128 corrections. It times append, index synchronization and record retrieval. Reversal checks happen outside timing. It contains no SQLite competitor, disk sync, concurrent writers or rendering. The low-read workload also changes the share of historical reads. Which conclusions survive these limitations? State what evidence would justify dedicated hardware or a new physical storage format.

Only now consult the [charter](charter.md), [benchmark plan](storage-benchmarks.md), [first native report](native.md), [record expansion](native-expansion.md) and [growth report](native-growth.md). Identify any claim that exceeds its evidence.

## Reproduce from clean sibling clones

Use Node 24 on little-endian Linux with g++ supporting C++17. Run in a disposable directory. The engine tests and inspector replay need no frontend install. Check for skipped native tests. The replay imports code from the supplied client checkout.

```sh
set -eu
git clone https://github.com/vlad-ko/synaplicity.git
git clone https://github.com/vlad-ko/unspoken-geometry.git
git -C synaplicity checkout --detach bb053da5882a6367026a09e45448e0cf55d4ea8a
git -C unspoken-geometry checkout --detach a529d2601c118f8945e4cd071d18323fa5ae2396774c19d49090f7fa119348b5
cd synaplicity
for module in history query minimum language; do
  cmp "src/$module.mjs" "../unspoken-geometry/public/vendor/synaplicity/$module.mjs"
done
node --test tests/*.test.mjs
(cd ../unspoken-geometry && node --test tests/platform.test.mjs)
node experiments/native/inspection.mjs ../unspoken-geometry
node experiments/native/growth.mjs > ../review-growth.jsonl
node --expose-gc benchmarks/revisions.mjs 2048
```

Distinguish what you ran, what you inspected and what you could not access. If you cannot run the code, label your review source-only. If you cannot access a repository, say so before drawing conclusions about its implementation. For the full UI, follow the [client README](https://github.com/vlad-ko/unspoken-geometry/blob/a529d2601c118f8945e4cd071d18323fa5ae2396774c19d49090f7fa119348b5/README.md).

## Return one page to the founder

Lead with **continue, narrow, pivot or stop** and the reason in plain English. Then give the strongest reason to adopt Synaplicity, the strongest reason to walk away, and the cheapest credible alternative. Separate the verdict on the developer product from the verdict on a native engine.

Rank the three most consequential findings by user impact. For each, cite a pinned file and function or exact experiment, state your confidence and give a small reproduction or a falsifiable prediction. Finish with one experiment that would change your recommendation, its baseline, success threshold and stop condition. Say what we should pause until that evidence exists. Put implementation details in an optional appendix.
