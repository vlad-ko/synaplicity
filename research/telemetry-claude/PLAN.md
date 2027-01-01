# Plan, frozen before the full run

Author: Claude. For [#53](https://github.com/vlad-ko/synaplicity/issues/53). Written from the issue text alone. I had read no comment, branch or result from Codex on this experiment.

**Question.** A release is found to have reported bad timings. Which conclusions about slow services still stand, and what is the cheapest correct way to find out?

Only the 100-service smoke case ran before this commit.

## What is compared

| Method | What it does |
|---|---|
| `scan` | SQL. Recomputes every claim from stored counts |
| `indexed` | SQL, the strong baseline. Finds what a correction touches through indexes and reads the rest from a stored answer |
| `js` | Keeps counts and surviving routes in memory. Visits only the stored groups a correction covers |
| `rust` | The same arrays and steps, with the loops in Rust loaded into Node |
| `synaplicity` | The current engine, plain workload only. It needs the application to name the routes that fell |

All methods share one SQLite file and one durable correction record, except the engine, which writes its own history.

## Choices the issue leaves open

- **A correction covers a build and bucket range**, whatever arrives later. The opposite reading, covering only what was stored at the time, is tested as an extension.
- **Overlapping corrections** keep a reading out until every correction covering it is lifted.
- **A bucket with no readings left** gives no route. The claim becomes unconfirmed and not false.
- **Mixed builds:** from reading 400 on, each service runs the next build. When that build's number is even, its readings never look slow. Withdrawing it can therefore create a route.

## Order of work

1. `verify.mjs 10000`. Every method must match `oracle.py`, which replays all 100 million readings without sharing code.
2. `bench.mjs 10000`. Three rounds, fresh processes, rotated order. It discards any timing whose answer is wrong.
3. `score.mjs` applies the rules below.

## Decision, fixed now

The main measure is **one durable correction followed by the list of what changed**, at p50 and p95.

1. **Keep answers in memory** only if `js` is at least 3 times faster than `indexed` on both, for at least 3 of the 4 plain corrections, and repays its loading time within 100 corrections.
2. **Use Rust** only if it is at least 3 times faster than `js` on both, for at least 3 of the 4.
3. **Return only changes** if building the changed rows is at least 3 times cheaper than building all 20,000, for every correction except the widest.
4. **Use the current engine here** only if it is no slower than `indexed` on the main measure.

If rule 1 fails, the recommendation is ordinary indexed SQL.

**Losing cases I expect:** one question after reopening should favour SQL. The widest correction should shrink every incremental method's advantage.

**My predictions:** rule 1 fails on narrow corrections, because the disk write costs the same for everyone. Rule 2 fails. Rule 3 passes. Rule 4 fails.
