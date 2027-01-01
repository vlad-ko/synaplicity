# What should the store keep nearby?

An investigator checks whether a faulty release hid a slow service. She tries a different threshold, revisits an earlier report, then scans hundreds of other releases. When she comes back to the first release, the store can reuse the evidence behind the question. It still has to calculate the answer.

We tested whether protecting frequently reused evidence during a scan justifies a more complex cache. **Keep ordinary LRU as the reference for now.** The protected cache missed the [criteria recorded before scoring](PLAN.md).

## What happened

Each row shows median total milliseconds for 6,000 requests across three seeds. Smaller is better. The first run overlapped briefly with the repository test suite. A second run used the same inputs without the test suite.

| First run | Indexed SQLite | Fixed selection | LRU | Protected |
|---|---:|---:|---:|---:|
| Stable | 181.38 | 70.64 | 73.14 | 69.94 |
| Moving | 176.79 | 164.47 | 64.19 | 69.39 |
| Scan | 168.16 | 107.34 | 128.06 | 104.85 |
| Uniform | 171.58 | 188.40 | 168.89 | 173.02 |

During scans, protection avoided 1,069 database lookups at the median. When the working set moved, it added 279. Both differences follow from the eviction policy. A second request promotes a list to one of 96 protected slots. Occasional scans rarely evict those lists, but the next investigation has less room to establish its own working set.

| Repeat | Indexed SQLite | Fixed selection | LRU | Protected |
|---|---:|---:|---:|---:|
| Stable | 167.41 | 69.41 | 52.88 | 52.31 |
| Moving | 161.81 | 162.38 | 69.64 | 71.73 |
| Scan | 163.50 | 110.61 | 125.22 | 99.71 |
| Uniform | 194.50 | 168.84 | 171.57 | 163.38 |

Only scans cleared the 20% threshold on repeat, with 20.4% saved versus 18.1% the first time. We required two streams. On repeat, scan p95 was 27.12 µs protected and 30.33 µs LRU. The corresponding moving values were 27.20 and 27.18 µs. Small time differences varied even with the same miss counts.

## Check the answers

Run from this directory with Python 3.10+ on Linux.

```sh
python3 bench.py > local.json
python3 report.py local.json
```

[First run](results.json) and [repeat](repeat.json) include per-seed totals, latency percentiles, misses, newly qualifying groups and replay times. The report prints these medians in that order, omitting p50. Allocation samples come from a separate uniform run.

Each run checked 576,000 requests including cold application-cache replays. Each request compares 32 groups before and after excluding the suspect release. An independent calculation sums the original inputs. The lookup subtracts suspect counts from totals. Both must agree on every group, including newly qualifying groups. A separate fixture generator is still needed to check the assumed data distribution.

The experiment models a parent and two sibling revisions by applying no extra readings, 20 fast readings or a batch of 20 with ten slow readings. The threshold is 10% or 12%. Every method uses the same immutable SQLite file. Each cached list includes all 32 groups even when the rule currently fails. A miss reads the full list. This is a Python retrieval experiment outside the engine. It models revision inputs in memory and reopens the database between passes. It does not test durable branch writes or recovery after a crash.

The fixed policy trains for 600 requests and fills selected entries on demand. LRU evicts the least recently used list. All caches hold at most 128 lists. Stable and moving streams direct 85% of requests to 64 releases, shifting every 750 requests in the moving stream. Scans alternate 150 requests to the hot set with 150 distinct cold keys. Uniform demand samples all 4,096 releases equally.

The repeat built 131,072 groups in 289 ms. The database occupied 2,654,208 bytes. Peak process RSS was 69,596 KiB including the oracle. Peak traced Python allocations in a separate uniform pass were about 26 KB for SQL, 348 KB fixed and 421 KB for either dynamic policy, including bookkeeping and temporary objects. These exclude native SQLite allocations. Time covers list retrieval, cache management, evaluation and result assembly. SQLite returns rows to Python for the same evaluation. No OS cache flush, network or raw telemetry ingestion is involved.

## What to test next

Try adding a new source to a previously empty group after its release has been cached. Require the new revision to see it, a sibling to remain isolated and an earlier revision to replay unchanged. The release key alone is safe here only because membership and access scope never change. A real cache needs immutable membership identities and visibility boundaries. A frequently read group gains no additional evidentiary weight.
