# Plan, frozen before the full run

Author: Claude. For [#53](https://github.com/vlad-ko/synaplicity/issues/53), after reading Codex's results in #54.

**Codex's question.** Can an index that looks only at changes discover a conclusion that had no support before? If so, what must an engine keep to do it?

Only small cases and random histories have run before this commit.

## Compared

| Method | Keeps |
|---|---|
| `sql` | Per-build counts and ordinary indexes. Recounts the buckets a change touches |
| `watch` | A general index in memory. Every input points to each rule it could affect, whether or not the rule holds |
| `support` | The same index without rules that are false today. The control, expected to fail |

`sql` and `watch` do the same durable work in one transaction: record the change, and save a row for each service whose routes changed. The main measure includes that write.

## Rules, fixed now

1. **Watching only support is unsafe** if the control gives any wrong answer.
2. **The general index earns its place** if it is at least 3 times faster than `sql` at p50 and p95, and repays its loading within 100 changes, on at least 3 of 5 changes: builds under 1, 10 and 100, tenant 0, and late readings.
3. **Saved answers serve history** if one past answer takes under 5 ms from a closed file and under 1 ms at p95 once open, with no index loaded.

**Predictions.** Rule 1 is confirmed. Rule 2 fails on narrow changes. Rule 3 passes.

Also reported, with no pass mark: the memory cost of watching both sides, and the time to find which single release hides a problem today.
