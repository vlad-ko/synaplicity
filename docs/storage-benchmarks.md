# Benchmark the history, then the application

[All guides](README.md) · [Storage charter](charter.md)

A user clicks a report and sees an alibi disappear. That interaction includes finding a revision, retrieving evidence, evaluating dependencies and drawing the result. A faster lookup may save very little of the time the user actually spends waiting.

Choose the operation you want to measure before comparing numbers.

| Question | Evidence | Unit of work |
|---|---|---|
| What does one more alternative cost? | [Shared branch indexes](#shared-branch-indexes) | Fork and first write, then reopen |
| What happens when the record is far back in history? | [Single-record lookup](#one-raw-record-at-increasing-depth) | One detached record or miss |
| How does indexed SQLite compare? | [Mixed revisions](#mixed-revision-reads-and-an-independent-sqlite-baseline) | Reads from a fixed in-memory history |
| Does faster retrieval reach the application? | [Inspector replay](native-expansion.md) | One inspection including result assembly |
| What if reports keep changing? | [Growing histories](native-growth.md) | A complete run of 128 corrections and their reads |

For the cost of evaluating an unchanged view, use the [comparison benchmark](prepared.md#reproduce-the-benchmark). The sections below follow the storage experiments in the order the questions arose.

## Research translated into tests

| Reference | What to borrow | Adaptation for Synaplicity |
|---|---|---|
| [BranchBench, benchmark design and evaluation](https://www.cs.columbia.edu/~kkaffes/papers/branchbench_arxiv26.pdf) | Measure branch lifecycle operations alongside a full branch, mutation and evaluation loop. Vary depth and fan-out. | Measure fork plus first commit, subsequent writes, first read, steady reads and abandonment separately. Track parent workload degradation with active children. |
| [Decibel, versioning benchmark](https://livinglab.mit.edu/wp-content/uploads/2015/12/decibel-paper.pdf) | Compare multiple branching patterns and single-version, multi-version and difference operations. | Hold logical content constant. Compare a line, wide siblings and a nested tree. Retrieve one version, many versions and the differences between two distant pins. |
| [Benchmarking Bitemporal Database Systems, §3.3](https://websci.informatik.uni-freiburg.de/publications/EDBT2014-Benchmarking-Bitemporal-Database-Systems.pdf) | Combine as-of reads, key histories and ranges over two time dimensions. | Record a late correction. Query the same historical event before and after disclosure at separate saved revisions. Check the earlier answer survives reopening. |

These are workload adaptations. No published benchmark scores are claimed. Our disclosure clock is application-specific and does not substitute for a database transaction clock.

## First probe · one change per sibling

Use Node 24.24.0 from the repository root. Use a fresh process for each run.

```sh
node --test tests/history-benchmark.test.mjs
for run in 1 2 3; do
  for n in 100 1000 10000; do node --expose-gc benchmarks/history.mjs "$n" 64; done
  node --expose-gc benchmarks/history.mjs 10000 8
done
```

The root is one batch. Each sibling appends one distinct source to the same parent. The harness checks the full original and every child against the input arrays, including parent ID, record order and sibling isolation. It first runs the portable history, then the file-backed adapter. A fork includes validation and its first write. Reopen includes connection setup, loading and replay. Full views after load include copying every visible record in Node. They are not indexed point queries.

### Baseline on 5edd7f8

Linux x64, AMD EPYC 9V45, Node 24.24.0, SQLite 3.54.1. Median of three fresh processes. Times in milliseconds. Fork p50 and p95 are medians of per-run percentiles. The 8-sibling run is for memory comparison only.

| Root rows | Siblings | SQLite adapter fork p50 / p95 | Reopen and load | Full view p50 | Heap growth during forks | DB file growth |
|---:|---:|---:|---:|---:|---:|---:|
| 100 | 64 | 0.035 / 0.093 | 1.43 | 0.068 | 0.26 MiB | 8 KiB |
| 1,000 | 64 | 0.077 / 0.156 | 6.99 | 0.731 | 1.79 MiB | 12 KiB |
| 10,000 | 64 | 0.734 / 1.073 | 72.17 | 7.026 | 28.02 MiB | 12 KiB |
| 10,000 | 8 | — | 24.18 | 7.374 | 3.56 MiB | 0 KiB |

The portable history alone grew by 27.66 MiB at 10,000 × 64. The two paths share implementation, so this is a diagnostic control, not an independent performance competitor. Heap growth is the difference in JS heap used after forced collection before and after forks. It excludes native SQLite memory. File growth is the main file after closing minus the main file after the root commit. Existing free page space can absorb writes. Neither number measures physical bytes written. OS cache was not flushed. No inference, rendering, competing writers, power loss or physical disk guarantees were tested.

### Why the original implementation grew

At the baseline revision, each new path rebuilt a map of ancestor IDs to validate references. The file stored the shared parent once, while every child held another index in memory. Reopening replayed the same work. The first change therefore targeted the in-memory index.

We kept the file format fixed. The acceptance criteria were identical results, at least four times less retained JS heap for 10,000 rows and 64 siblings, and no more than a 20% increase in median full-view or reopen time. We also checked stale writes, missing premises and old revisions after a parent advanced.

## Shared branch indexes

30 December 2026

Each path indexes its own changes and retains a link to the exact parent revision. This removes repeated indexing of shared records. Missing IDs and distant references can now require a lookup at every level of a deeply nested history. Full views still copy visible records. Measure deep chains before extending the result beyond siblings.

Run `node --expose-gc benchmarks/history.mjs 10000 64` on 4501c54 and this change. Repeat with 1000 records. Linux x64, Node 24.24, SQLite 3.54.1, five fresh process pairs per size, alternating order. Medians of the file-backed results for 64 one-record siblings follow. Times are milliseconds.

| Parent rows | Index | Incremental JS heap bytes | Fork + write p50 / p95 | Reopen + load | Full view p50 / p95 | Closed bytes |
|---:|---|---:|---:|---:|---:|---:|
| 1,000 | copied | 1,877,872 | 0.077 / 0.230 | 5.383 | 0.672 / 1.046 | 106,496 |
| 1,000 | shared | 55,768 | 0.026 / 0.088 | 2.374 | 0.641 / 0.895 | 106,496 |
| 10,000 | copied | 29,384,088 | 0.878 / 2.249 | 74.511 | 7.256 / 9.586 | 901,120 |
| 10,000 | shared | 81,288 | 0.028 / 0.116 | 17.281 | 6.980 / 8.400 | 901,120 |

The change met the local criteria at 10,000 rows. Forced-GC deltas are noisy and exclude native memory. Both versions use the same SQLite adapter. This isolates an index change within Synaplicity. A competitive comparison still needs an independently implemented baseline with matching guarantees.

## One raw record at increasing depth

Run `for d in 0 64 512 2048; do node --expose-gc benchmarks/point.mjs "$d"; done` on Node 24.24. Each portable history has 4,096 rows. The last d rows are one-record nested forks. Compare a cloned result from the existing index, a separately built Map of a single pinned view, and a new view plus find. All three check the same original row, last row and absent key. No disk, policy filtering or rendering.

Linux x64 exploratory run, one fresh process per depth. Times below are microseconds per read, median of 11 batches after three warmups. Batches have 1,000 reads or one full view. Repeated keys favor warm caches. Heap measurements after forced GC are approximate.

| Fork depth | Original row via get | Last row via get | Missing via get | Original via Map | Original via full view | History setup ms / heap MB | Extra Map setup ms / heap MB |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 3.77 | 2.24 | 0.04 | 3.16 | 7145 | 33.4 / 1.36 | 13.0 / 0.96 |
| 64 | 3.07 | 2.12 | 0.62 | 2.00 | 9152 | 67.1 / 1.41 | 11.8 / 0.86 |
| 512 | 8.12 | 2.20 | 6.06 | 2.27 | 8281 | 36.2 / 1.66 | 8.1 / 0.88 |
| 2048 | 29.48 | 2.27 | 29.69 | 2.48 | 7714 | 78.6 / 2.27 | 7.0 / 1.00 |

Repeated distant lookups and misses lose to a prepared Map. At the deepest pin, roughly 260 repeated root reads could repay its construction time on this run. Retain this counterexample. Measure mixed pins and eviction costs before introducing automatic caching. The Map is an application-side alternative for one immutable revision. This test does not compare database products.

## Mixed revision reads and an independent SQLite baseline

Run `for d in 16 2048; do for i in 1 2 3; do node --expose-gc benchmarks/revisions.mjs "$d"; done; done`. Linux x64, Node 24.24, SQLite via node:sqlite. Two chains reuse IDs after one shared root. For each depth and reader, check all expected records and misses before timing. The mixed trace cycles through root, local, intermediate and absent keys across pins. Each table cell is the median over three fresh processes of median batch time per read in microseconds. Eleven measured batches of 1,024 probes follow three warmups, rotating reader order.

| Depth | Workload | get | prepareGet | Indexed SQLite |
|---:|---|---:|---:|---:|
| 16 | Mixed | 2.72 | 2.63 | 8.17 |
| 2048 | Mixed | 21.82 | 3.34 | 13.15 |
| 2048 | Root | 24.52 | 3.31 | 11.17 |
| 2048 | Local | 3.80 | 3.83 | 9.71 |

At depth 2,048 the validated history took 152.3 ms and ~3.21 MB JS heap to build. Preparing cost another 6.21 ms and ~0.73 MB. SQLite loaded in 13.76 ms using 430,080 bytes of pages. At depth 16 the corresponding setup times were 3.56, 0.38 and 3.57 ms, with ~84 KB heap, ~41 KB extra heap and 8,192 bytes of pages. GC deltas are noisy and page counts exclude process overhead.

All readers return detached objects from a fixed in-memory fixture. SQLite uses a prepared composite key lookup and JSON decode. The generator supplies subtree ends directly, without commit validation or a mutable history API. Setup numbers describe different work. No durability, concurrency, policy filtering, rendering or general database superiority is measured. SQLite beats unprepared distant reads. Preparation barely helps local reads. At the deep mixed median its extra cost amortizes after roughly 340 reads on an already loaded history. Keep it opt-in.

## Growing histories

The [path copying experiment](native.md) compares equivalent C++ and JavaScript index layouts with full copies and indexed SQLite. It measures integer lookups after incremental construction. Keep these results separate from the record retrieval and durable adapter measurements above.

The [application replay](native.md#does-the-advantage-reach-an-application) measures the same packed layout through Node-API, including detached records and evidence inspection. The binding loses on small single-key requests. Keep this workload alongside the isolated loop.

The [single-call replay](native-expansion.md) measures record preparation and expansion separately from native index lookup. Compare the two-read JSON control before attributing improvements to native execution.

[Interleaved corrections and reads](native-growth.md) reports whole-trace ranges and raw environment data for four readers. Keep the low-read counterexample when evaluating changes.

## Planned matrix

- Vary one factor at a time first: prefix size, history depth, sibling count, mutation size and overlap. Then mix hot and cold branches, active writers, abandoned branches and late corrections. Bound each run by a declared resource budget.
- Compare complete copies as an oracle at small scale, indexed parent/delta storage and the candidate. Require matching visibility, payload, isolation, sync policy and result cardinality. Include head, arbitrary old revision, key history, diff, full snapshot, restore and reclamation. Mark unsupported operations explicitly.
- Report time to first result, throughput at stated concurrency, p50/p95 and p99 only with adequate samples, bytes per change, read and write amplification, resident memory, recovery and retained space after cleanup. Keep durable writes separate from in-memory speculation.
- Use captured interactions from Unspoken Geometry and a second domain. Separate storage time, optional support evaluation, transfer and painting. Keep earlier counting, withdrawal and minimum-search experiments in the evaluator suite.
