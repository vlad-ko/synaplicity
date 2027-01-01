# How much history does a correction need?

January 1, 2027 · Synthetic research · Python 3.12.16, NumPy 2.3.5, one Linux x86-64 host. These are in-memory algorithms outside Synaplicity. No customer data.

A service counts as slow when at least one in ten readings is slow. A source retracts its oldest day. Which services cross the threshold? Across possible retractions, how many ways can the **net number** of slow services change?

## H1 · Exploratory raw pilot

[Code](scale.py) · [Original measurements](results.jsonl). Each day has 64 one-byte binary readings per service. Generate independent draws with 10% slow, deliberately near the boundary. Store the slow count per service per day and prepare totals. Withdraw day zero for the first 1, 100 or 10,000 services. Verify the changed IDs against replay. Timings below cover all 10,000 services.

| Days | Raw readings | Build daily counts | Replay raw sums | Update and find changed IDs | Lost / gained |
|---:|---:|---:|---:|---:|---:|
| 30 | 19.2M | 10.09 ms | 16.12 ms | 0.027 ms | 378 / 216 |
| 365 | 233.6M | 120.53 ms | 196.35 ms | 0.027 ms | 89 / 56 |
| 1,825 | 1.168B | 561.52 ms | 1,167.54 ms | 0.028 ms | 44 / 37 |

At five years, generation took 14.15 s, rolling daily counts into totals took 13.16 ms and peak process RSS reached 1,204,656 KiB. Medians use three builds and replays, seven rollups and 31 updates. Replay sums surviving samples. Updates assume totals and affected IDs already in memory. Neither path includes disk, revision writes, reason construction or network costs.

**Surprise.** With one independent switch per service, exact counting took 1,274 ms at 30 days and 197 ms at five years. Far fewer services switched in the latter draw. History length alone is a poor predictor. These draws differ and the fraction withdrawn shrinks. Also, two histories with one slow reading out of eleven can disagree after removing the first reading. Daily counts lose that ordering.

## H2 · Trillion-scale representation

[Plan recorded after H1](PLAN.md) · [Code](follow.py) · [Samples](follow.jsonl). Generate 18.25 million binomial counts directly, each representing 64,000 readings. The implied 1.168 trillion readings were never ingested. The 36.5 MB array holds counts only. Fixed denominators and implicit service/day positions make this possible. Setup took 666 ms, rollup 9.24 ms, fresh surviving sum 8.15 ms. All services agreed with recomputation. 34 lost and 48 gained support.

Assign service i to group i modulo the number of groups. Each switch independently retains or withdraws day zero for its entire group. Add the signed group changes by dynamic programming, tracking the number of assignments for each net change. Every zero change doubles multiplicity. The second method defers those doublings to a single shift per result.

| Switches | Distinct net changes | Original ms | Deferred ms |
|---:|---:|---:|---:|
| 12 | 25 | 0.03488 | 0.03356 |
| 32 | 39 | 0.08044 | 0.06597 |
| 64 | 53 | 0.16051 | 0.11398 |
| 1,000 | 83 | 4.78552 | 0.38470 |
| 10,000 | 83 | 182.89359 | 0.47570 |

Five-run medians include grouping after both verdict arrays exist. Original ran first. Tiny differences are inconclusive. Histograms matched and summed to 2^switches. H1 independently enumerated all 4,096 assignments at 12 switches. Larger checks share logic. At 32 switches we counted 4,294,967,296 combinations without visiting each. Net change can conceal which services switched. These counts give no probability without a distribution over switches.

## H3 · Failed generalization

[Failing examples](follow.py) · [Recorded mismatch](follow.jsonl). With one slow reading in twelve, withdrawing either of two fast readings leaves 1/11. Losing both gives 1/10. Adding the individual effects predicts zero change in all four cases. Replay finds one new conclusion. In a fictional conversation either delay or noise can explain a pause. Only removing both leaves it unexplained. The same shortcut fails again. This says nothing about the speaker’s intent.

**Reject adding individual effects when choices interact.** A zero contribution in isolation cannot justify dropping evidence. Preserve the groups and sources even when a particular aggregate can skip work.

## H4 · Exploratory repair, narrower question

[Code](chain.py) · [Samples](chain.jsonl). Give each adjacent pair of switches one H3 service. How many assignments reveal **at least one** new claim? Count assignments with no adjacent withdrawals by remembering whether the last switch was withdrawn, then subtract from the total. Exhaustive replay agreed for sizes 2 through 16. At 32 switches, 4,289,264,409 assignments revealed a claim. At 10,000, the median was 1.60 ms over 11 runs. This computes a different answer from H2 and exploits a chain. It does not handle arbitrary overlap.

## Replay and next decision

Run from this directory with NumPy installed and assertions enabled. Allow several GB of RAM. Keep original samples when repeating.

```sh
python scale.py > raw-repeat.jsonl
python follow.py > summary-repeat.jsonl
python chain.py > chain-repeat.jsonl
```

Next, hold the same events fixed and vary overlap from separate groups to chains to shared hubs. Compare exact answers with exhaustive small controls. Include a correction inside a bucket and a source whose identity arrives late. Measure retrieval and historical replay separately. Revisit storage design when source-level retrieval dominates. No production change or enterprise capacity claim follows from this run.
