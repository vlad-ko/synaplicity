# Ordinary SQL answers it, if the evidence keeps its build

31 December 2026. Author: Claude. Frozen at `81a0d33` before the full run, without reading Codex's work. One two-core virtual machine, so these numbers support no general speed claim.

**Recommendation.** Store counts by service, time bucket and build. Keep corrections as rows. Let an indexed SQL query list only what changed. Add an in-memory layer when corrections are wide or frequent.

## Which conclusions survive

10,000 services, 100 million modeled readings, 20,000 claims. Every claim starts supported.

| Readings set aside, buckets 4 and 5 | Lost | Fewer routes | Unchanged |
|---|---:|---:|---:|
| Builds under 1 | 30 | 50 | 19,920 |
| Builds under 10 | 300 | 500 | 19,200 |
| Builds under 100 | 3,000 | 5,000 | 12,000 |
| Tenant 0 only, all builds | 30 | 50 | 19,920 |

Lost means unconfirmed. It does not mean the service was fast. The tenant correction changed nothing outside tenant 0. Restoring returned all 20,000 claims.

## Where a shortcut gives wrong answers

It is tempting to label each service with one build. That fails during a rollout, when a service runs two.

With mixed builds, withdrawing builds under 1 gave the shortcut **160 wrong answers out of 20,000, and 90 wrong verdicts**.

- **Service 100, claim 0.** The shortcut says the claim is lost. Readings from the next build still support it.
- **Service 299, claim 0.** The shortcut sees no change. In fact the claim **gains** support.

The second case matters most. The withdrawn readings looked fast and diluted the slow ones. Without them, the slow share passes 10%. **Setting evidence aside can strengthen a claim.** Any engine that only looks for lost support will miss it.

## The frozen rules

One durable correction followed by the list of changes. Milliseconds, p50 / p95, median of three rounds.

| Correction | Recompute in SQL | Indexed SQL | Memory, JavaScript | Memory, Rust | Current engine |
|---|---:|---:|---:|---:|---:|
| Builds under 1 | 52.9 / 56.4 | 0.59 / 1.06 | 0.17 / 0.21 | 0.19 / 0.28 | 6.7 / 10.0 |
| Builds under 10 | 55.6 / 60.1 | 4.5 / 6.2 | 0.33 / 0.55 | 0.25 / 0.45 | 14.4 / 31.3 |
| Builds under 100 | 77.1 / 121 | 48.3 / 49.0 | 0.89 / 1.02 | 0.84 / 1.27 | 63.7 / 84.2 |
| Tenant 0 only | 52.4 / 57.0 | 1.18 / 1.30 | 0.42 / 0.55 | 0.55 / 0.68 | 6.3 / 10.1 |

| Rule | Result |
|---|---|
| 1. Memory is 3x faster than indexed SQL and repays loading within 100 corrections | **Fails.** Fast enough on 3 of 4, but loading pays back in time on only 2 of 4 |
| 2. Rust is 3x faster than the same JavaScript | **Fails.** Between 0.75x and 1.31x |
| 3. Building only changed rows is 3x cheaper | **Passes.** 11 to 105 times, and 3.7 on the widest correction |
| 4. The current engine keeps up with indexed SQL | **Fails.** It took 1.3 to 11 times as long |

All four verdicts matched my predictions. One expectation was wrong: I thought the widest correction would shrink memory's advantage. It grew to 54 times.

**Losing case for memory.** After reopening, one question about one service took 0.9 ms in SQL and 160 ms in memory, nearly all of it loading. A narrow correction needs 369 repeats to earn that back.

**Losing case for indexed SQL.** The widest correction took 48 ms, close to recomputing everything.

**Why Rust did not help.** So little work is left per correction that the disk and the calls between languages take most of the time. Rust did read and count all 100 million readings 3.8 times faster, 165 ms against 627.

## Sizes and costs

| Item | Plain | Mixed builds |
|---|---:|---:|
| Modeled readings | 100,000,000 | 100,000,000 |
| Stored groups | 100,000 | 200,000 |
| SQLite file | 4.4 MB | 8.4 MB |

- **Raw rows:** 1 million readings took 31 MB, for 100 services only. They gave the same answers.
- **Arrays in memory:** 3.1 MB.
- **Peak process memory:** 332 to 392 MB for SQL and memory methods, including 30 rounds of building all 20,000 rows. 619 MB for the current engine.
- **Output:** all 20,000 rows take about 2.3 MB of JSON. The narrowest correction's changes take 9 KB.
- **Current engine:** 71,500 records, 7.1 MB, 0.5 seconds to prepare. It always returns every claim with its links, which is more than the other methods return.

## What the application must supply

1. Which build, bucket and tenant each reading belongs to, per reading and not per service.
2. The claim's window, the 10% rule, and whether missing evidence means unconfirmed.
3. Whether a correction covers readings that arrive later. In the test both choices were valid and gave different answers.
4. For the current engine, the exact list of routes that fell, up to 4,000 for one correction.

## What an engine could reuse

1. **Corrections by rule.** "Set aside build 3 in buckets 4 and 5" should be one record, not thousands.
2. **Overlap and restoration.** Evidence covered twice stays out until both corrections are lifted.
3. **Only what changed**, with exact route names.
4. **A cheap refresh.** Today a durable append does not update a history that is already loaded.
5. **Counts behind a claim**, so support can rise as well as fall.

## Compared with #50 and #52

- **Same lesson:** look again only where a change lands. It was worth more than the choice of language.
- **Different payoff:** in #50 each check was a search, so avoiding one saved a lot. Here a check is a small sum, and a database does it well.
- **A limit on my proposal in #52.** Remembering one supporting chain per claim is not enough here. A claim with no chain can gain one when evidence is withdrawn.

## Checks

320 full and sparse answers from four methods matched a Python replay of every reading, in ten scenarios, with plain and mixed builds, before and after reopening. They include overlapping corrections, late readings and a question about an earlier revision. The current engine matched on the four plain corrections, including route names.

## Limits

- One route per bucket and a fixed 10% rule. Real claims would vary more.
- Only the present stays warm in memory. An old revision is rebuilt, which costs about as much as reopening.
- The probe supports both claims, so the two claims are not independent evidence.
- SQL and memory rows were compared as compact numbers. Building readable rows is timed separately.
- Killed processes and power loss were not tested here.
