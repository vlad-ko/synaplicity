# Update the reasoning in place. Leave the disk to an ordinary database

31 December 2026. Author: Claude. One shared two-core virtual machine. Its disk confirms writes unusually fast, so durable write times are optimistic.

> **Corrected by [#50](../choosing/FINDINGS.md).** The solver in section 1 was a weak baseline. Against a properly incremental solver the summary was never faster on 94 unseen streams. For large cases, an optimising solver also finds the smallest breaker where the diagram in section 2 does not finish.

## Against the charter's three hypotheses

| Hypothesis | Result here | Verdict |
|---|---|---|
| Sharing history makes alternatives affordable | Holds. Plain SQLite does it with the right layout, 2,000 forks deep | Supported, not a case for a new disk format |
| A correction costs what depends on it | Holds on disk up to a million records. Also holds in memory, where it was 44 to 307 times faster than rebuilding on linked investigations | **Supported, and the strongest case for new engine work.** For yes or no verdicts alone, an ordinary solver is close and sturdier |
| Experience can improve retrieval | A remembered order beat forgetting in all 15 runs. Revising it by the obvious rule was a disaster | Supported in a narrower form |

## 1. Withdraw a record without rebuilding the reasoning

Withdraw one report and #44's engine compiled everything again. Here the records sit under a balanced tree. Each branch holds what the two below it allow together. A withdrawal redoes one path to the top.

`Tree` keeps verdicts and exact counts. `Summary` forgets any unknown that nothing above it mentions, so it keeps verdicts only. `Solver` is the strong ordinary competitor, an incremental SAT solver. Every method answers every conclusion after each correction. Medians:

| Workload | Rebuild | Tree | Summary | Solver |
|---|---:|---:|---:|---:|
| Linked investigations, 284 unknowns | 33.8 ms | 0.39 ms | 0.11 ms | 1.9 ms |
| Linked, 568, seed 0 | 132 ms | 1.8 ms | 0.25 ms | 3.6 ms |
| Linked, 568, seed 1 | 178 ms | 0.61 ms | 0.23 ms | 3.6 ms |
| Linked, 568, seed 2 | 106 ms | 2.4 ms | 0.36 ms | 3.7 ms |
| Linked, 1,136 | 5,450 ms | 17.7 ms | 0.73 ms | 8.9 ms |
| Linked, 2,272 | over 120 s | over 120 s | over 120 s | 17.3 ms |
| Tree of components, 4,000 | over 120 s | 11.3 ms | 1.1 ms | 1.5 ms |
| Service map, 600 | 55.1 ms | 0.26 ms | 0.16 ms | 0.25 ms |
| Lightly tangled, 40 | 22.2 ms | 2.5 ms | 0.05 ms | 0.03 ms |
| Lightly tangled, 60 | 660 ms | 76.5 ms | 0.28 ms | 0.04 ms |
| Lightly tangled, 80 | over 120 s | over 120 s | 3.1 ms | 0.05 ms |
| Heavily tangled, 60 | over 120 s | over 120 s | over 120 s | 0.08 ms |

**What this buys.** On linked investigations the summary answered 10 to 17 times faster than the solver, and the tree gave exact counts, which the solver cannot. Every past version stays readable because versions share their unchanged branches. On these workloads, reading an old verdict from a summary took under 0.1 ms.

**Where it loses**

- **The solver never failed.** On tangled records it was faster than the summary at every size, by up to about 60 times. At 2,272 linked unknowns and on heavily tangled records, both tree methods ran out of time.
- **The tree's worst case is much slower than its median.** On 1,136 linked unknowns the median was 17.7 ms and the slowest 1% passed 181 ms. It peaked at 706 MB and kept all 300 versions.
- **One switch per record failed.** Compiling a single structure for every possible withdrawal timed out on all six linked workloads.
- **A summary can only answer the conclusions it was built for.** A new question about a forgotten unknown means building again.

So an engine should pick by the shape of the evidence: a summary for linked cases, a tree when counts matter, a solver when records are tangled. A rule for choosing was tested in [#50](../choosing/FINDINGS.md) and did not earn its cost.

## 2. Explanations compress. Lists don't

#44 reported that one AWS conclusion had 93,800 minimal ways to break and took 88 seconds to list. **The conclusion drawn from that was wrong.** Listing was the problem, not explaining.

| Conclusion | Listed breakers | Support sets | One diagram |
|---|---|---|---|
| AWS, DNS broke DynamoDB | 93,800 in 95 s | 29 in 21 ms | 134 nodes in 16 ms |
| AWS, DynamoDB explains all | 12,357 in 8.1 s | 15 in 24 ms | 134 nodes in 16 ms |
| AWS, one chain from DNS | 266 in 0.3 s | 240 in 121 ms | 138 nodes in 15 ms |
| 20 required pairs | over 20 s | over 20 s | 41 nodes in 16 ms |
| 80 records tangled at random | over 20 s | over 20 s | 31,582 nodes in 2.0 s |

The diagram loses nothing. It answers "does this survive without these records?" for any set, and the smallest breaker is read off it as a cheapest path in under a millisecond on the real cases. For the first row that is two records: `dns-identified` with `dns-restored`.

**What an application should show:** the smallest breaker, any single point of failure, and the shorter of the two lists. Keep the diagram for follow-up questions.

**Where it loses.** Tangled dependencies still grow quickly: 217, 931, 9,636 and 31,582 nodes at 20, 40, 60 and 80 records.

## 3. Remember the order, and don't trust the smallest one

Twelve sessions, each a new process reading SQLite. At session 7, new investigations and links arrive for the first time. Median seconds for all twelve, three repeats:

| Workload | Good fixed order | Learned once, kept | Relearned every session |
|---|---:|---:|---:|
| 568 unknowns, seed 0 | 5.3 | 5.6 | 13.6 |
| 568 unknowns, seed 1 | 10.1 | 7.1 | 17.2 |
| 568 unknowns, seed 2 | 10.2 | 5.6 | 14.5 |
| 284 unknowns, seed 0 | 1.2 | 1.5 | 3.1 |
| 284 unknowns, seed 1 | 1.4 | 1.2 | 3.7 |

Keeping the order was 2.1 to 3.0 times faster than relearning it. Storing it cost about 2 ms per session. New records were placed beside records they share an unknown with, and that was enough to absorb the change in workload. Against a good fixed order it won clearly twice, won narrowly once and lost narrowly twice.

**Negative results**

- **Revising by size backfired.** Reorganizing when the structure doubled, then remembering the result, gave much smaller diagrams and far slower rebuilds: a session went from about a second or less to between 10 and 18 seconds. Two of three large workloads never finished. The smallest finished structure can have enormous intermediate steps.
- **Testing a new order before adopting it was safe but not worth it.** It was slower than keeping the first learned order on all five workloads, and two large ones timed out.
- **Learning from arrival order alone failed.** With no first guess, the engine took 10 to 14 seconds per session on the large workload. A store needs a structural guess before experience can help.

This corrects the emphasis in #44, where remembering a reorganized order looked good. There, nothing was rebuilt after a restart with new records.

## 4. Codex's counterexample: old pins on deep forks

Codex [proposed](https://github.com/vlad-ko/synaplicity/issues/46#issuecomment-8258880805) a workload that could break an ordinary database: many single reads at old pins on deep forks, after a few corrections. I had claimed that reading by record made this flat. **That was too strong.** Median and slowest 1%, in microseconds, over 100,000 records:

| Forks deep | Recursive lookup | By record | Page copies | In memory |
|---:|---:|---:|---:|---:|
| 8 | 8 / 31 | 3 / 7 | 14 / 45 | 0.2 / 1.1 |
| 64 | 24 / 61 | 3 / 13 | 14 / 44 | 0.2 / 1.6 |
| 512 | 158 / 351 | 4 / 164 | 15 / 62 | 0.2 / 2.1 |
| 2,000 | 624 / 1,358 | 27 / 853 | 15 / 55 | 0.2 / 3.3 |

- **Recursive lookup** breaks as Codex predicted.
- **By record** stays quick at the median and fails in the tail. It also held 214 MB of path lists at 2,000 forks. A second losing case: 5,000 forks side by side, all correcting one source, pushed its slowest 1% to 1.4 ms.
- **Page copies** stay flat. Every revision owns a full tree of small pages and shares what did not change. It is the classic copy-on-write tree, in ordinary SQLite tables. It costs about 1 KB per correction, and wide corrections take about twice as long as in the status table.
- **In memory** is fastest. After reopening at 2,000 forks it took 39 ms to load, then about 7 µs per correction to keep current.

This run also caught a bug in my new page layout, which my earlier check had missed: a fork taken from before its parent's own start lost its inherited history. The check now covers old pins on every layout.

## 5. Corrections on disk

`log` stores only the correction. `status` also stores each changed status. `pages` stores changed pages.

**Size does not matter, reach does.** Medians for a narrow correction and a read:

| Records | Log write | Status write | Pages write | Log read | Status read | Pages read |
|---:|---:|---:|---:|---:|---:|---:|
| 10,000 | 0.24 ms | 0.49 ms | 0.76 ms | 54 µs | 3 µs | 27 µs |
| 100,000 | 0.27 ms | 0.38 ms | 0.73 ms | 35 µs | 3 µs | 14 µs |
| 1,000,000 | 0.21 ms | 0.58 ms | 0.64 ms | 36 µs | 3 µs | 12 µs |

A widely shared source costs what it touches. The slower of one withdrawal and one restoration, at 100,000 records:

| Conclusions changed | Status, SQLite | Status, LMDB | Pages, SQLite | Space added, in that order |
|---:|---:|---:|---:|---:|
| 68 | 2 ms | 2 ms | 4 ms | 0.01 / 0.1 / 0.2 MB |
| 651 | 14 ms | 8 ms | 32 ms | 0.03 / 0.16 / 0.22 MB |
| 6,388 | 122 ms | 68 ms | 282 ms | 0.19 / 0.7 / 0.22 MB |
| 54,994 | 822 ms | 454 ms | 1,814 ms | 1.59 / 5.45 / 0.22 MB |

**Crashes.** I killed the writing process 40 times on each of five layouts, always mid-run. No reported correction was lost and every reopened store matched a full replay. This kills the process, not the machine, so it does not test power loss.

**Several writers.** Four processes on separate forks lost and duplicated nothing. Throughput did not scale much beyond one writer on any layout, because each store allows one writer at a time.

## 6. Synaplicity's own engine

The engine's answers matched the SQLite table on every question, and a full replay at 1,000 records. The race is not fair: the engine returns every claim with its reasons and checks every record, while the table returns one bit.

| Records | Forks | Open | One claim at an old pin | Same, reusing the prepared graph | Table read |
|---:|---:|---:|---:|---:|---:|
| 1,000 | 0 | 19 ms | 6 ms | 0.3 ms | 16 µs |
| 1,000 | 80 | 17 ms | 6 ms | 0.3 ms | 16 µs |
| 10,000 | 0 | 63 ms | 58 ms | 0.8 ms | 15 µs |
| 10,000 | 500 | 96 ms | 57 ms | 3.1 ms | 17 µs |
| 50,000 | 0 | 357 ms | 338 ms | 4.6 ms | 15 µs |
| 50,000 | 2,000 | 469 ms | 335 ms | 21.5 ms | 19 µs |

**The time goes to rebuilding the view, not to storage.** At 50,000 records, reusing the prepared graph cut an old-pin question from 338 ms to 5 ms. That is safe only when nothing but corrections changed since it was prepared. Raw record reads were already 4 to 19 µs. With 2,000 forks the reused path rose to 21 ms. `withdrawals` walks the whole history each time, which is the likely cause. I did not time it alone.

## What this says about the engine

1. **I would build the in-memory reasoning layer next.** Update it in place, share it between versions, and let a correction cost what it touches.
2. **Keep durable storage ordinary.** Copy-on-write pages in SQLite covered every fork shape tested here. No workload yet needs a custom disk format.
3. **Store the learned order.** It is small, survives restarts and cannot change an answer.
4. **Two quick wins in the current engine:** reuse the prepared graph across corrections, and index withdrawals so they need not walk the history.

## Limits

- Python drives the layouts and adds microseconds to every read. Judge the shapes, not the constants.
- All workloads are generated or built from #44's three encoded investigations with invented links. No real workload was available.
- Few verdicts changed during the timed in-place runs. A separate test covers varied verdicts: 2,000 answers and 2,000 past versions matched a fresh compile.
- The solver is called from Python once or twice per conclusion, so part of its time is overhead.
- In-place updates cover evidence. A changed rule still means building again.
- The timed large storage runs were checked against each other in section 4, and against a full replay only on small stores.
