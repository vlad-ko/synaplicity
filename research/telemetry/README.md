# Which incident reports still hold after a telemetry correction?

An engineer discovers that a collector reported bad latency for two intervals. Before an incident update goes out, the team needs to see which reports lost their last source and which still have independent evidence.

We wrote 100 million synthetic readings to SQLite. Withdrawing one build across tenants changed 80 of 20,000 claims. **Thirty lost all support. Fifty still had another reason to stand.** Losing support leaves a claim unconfirmed. It says nothing about whether the service was actually healthy.

## Reproduce the run

Use Python 3 on Linux and Node 24 from this directory. Allow several GB of scratch space. Each run requires fresh database names. Use 100 services for a million-row smoke test or 10000 for the published run.

```sh
python3 generate.py run.db 10000 > local-ingest.json
node replay.mjs run.db > local-read.json
python3 mixed.py
```

[Issue #53](https://github.com/vlad-ko/synaplicity/issues/53) defines the inputs for independent replication. The generator groups 1,000 readings by service and bucket. A bucket qualifies if at least 10% took 500 ms or longer. The application gives Synaplicity one route per qualifying bucket in each overlapping window (0 through 5 and 4 through 9). Each route needs both the aggregate and its build's validity for that bucket. An independent probe can support both windows.

We branch four times from the same revision, withdraw evidence for buckets 4 and 5, then withdraw each correction. After reopening the history we compare the original, four corrected and four restored snapshots with SQL. All 180,000 claim comparisons matched on ID, change and exact surviving route IDs. The local correction left other tenants unchanged. This checks scope, not access control.

## What a responder waits for

Warm milliseconds, median / p95. Each column uses 30 reads after five warmups. We alternate the full comparisons and measure the changed rows in a separate phase. See [samples](results.json) and [ingestion](ingestion.json).

| Scope | Lost / fewer routes | Synaplicity full | SQL full | Synaplicity then filter | Indexed SQL changes |
|---|---:|---:|---:|---:|---:|
| Build 0 | 30 / 50 | 13.86 / 22.83 | 23.71 / 36.76 | 13.01 / 29.79 | 0.22 / 0.39 |
| First 10 builds | 300 / 500 | 18.14 / 60.86 | 24.72 / 49.43 | 14.17 / 21.64 | 1.45 / 2.09 |
| All builds | 3000 / 5000 | 30.03 / 41.67 | 22.57 / 46.57 | 23.37 / 32.03 | 14.30 / 19.91 |
| Tenant 0 only | 30 / 50 | 15.28 / 26.78 | 24.84 / 45.73 | 12.50 / 19.59 | 0.49 / 0.81 |

Both paths return sorted route IDs. SQL groups prepared in-memory routes with the correction supplied directly. Synaplicity resolves the correction from loaded history and compares a prepared graph. SQL has no equivalent history cost here. JSON encoding is separate. For build 0 it adds 2.59 ms at the median for all answers and 0.02 ms for changes. No network transfer was timed.

SQLite took 23.78 s for inserts and 24.68 s for aggregation across ten batches. A pinned reader retained its earlier view across each batch. Checks and checkpoints took another 2.46 s. The database occupied 1,983,447,040 bytes. Synaplicity used 72,500 base records and a 7,913,472-byte history. Building records took 110 ms, writing 841 ms, reopening and loading 768 ms and preparing 421 ms. SQL prepared routes in 88 ms and its extra index in 7.5 ms. The combined Node process peaked at 806,524 KiB.

## Where the model breaks

Run [mixed.py](mixed.py). Two buckets each have 100 slow readings out of 1,000 across three builds. Remove builds 0 and 1. One bucket has zero slow readings left. The other has 100 out of 500. The original totals alone cannot distinguish them. We checked per-build counts against raw SQL through overlapping withdrawals and restorations. This separate fixture also caught an incorrect initial expectation about when build 0 returns.

The application must retain enough detail to recompute thresholds. This includes buckets below threshold that could qualify after a correction. The main replay assumes one build per service and a fixed graph. New evidence requires a fresh preparation here.

The next engine test should return only affected claims and compare their exact routes against indexed SQL. The current comparison walks the ordered graph and emits every claim. Test late arrivals and mixed builds before extrapolating. One synthetic host with a single writer tells us little about sustained ingestion, production telemetry or a trillion physical rows. No vendor data or services were used.
