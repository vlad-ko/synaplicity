# Experiment register

Use this register for individual trials, including failed, stopped and inconclusive ones. The [decision history](../CHANGELOG.md) records the smaller set of findings that change direction. Start with the [research map](README.md) for the problem a trial serves.

## January 1, 2027

The first three entries backfill selected turning points from the [retrospective](2027-01-01.md). Earlier work remains in the linked studies.

| Trial | What we expected or asked | What happened | What survives |
|---|---|---|---|
| [#52](https://github.com/vlad-ko/synaplicity/pull/52) | Would switching beat a solver with memory? | Failed at 1.16× its time. | Separate selection from reusing reasons. |
| [#63 correction](https://github.com/vlad-ko/synaplicity/blob/94640287954476b44f766295e5476b411508cd77/research/foundations-claude/CORRECTION.md) | Did combining pieces win on verdicts? | Stronger solver reversed the earlier comparison on six streams. | Retest counts and costs separately. |
| [#66](2027-01-01.md#the-blind-planner-test) | Can planning stay near the fastest method? | Passed 80/80. Broader total tied. | Revisit for latency. Cutoff chosen after scoring. |
| [H1](https://github.com/vlad-ko/synaplicity/blob/9291926f18365753e5d43d0d7cc88f532ffa42b0/research/history-scale/README.md) | How does history affect correction cost? | Exploratory. Longer histories took longer to replay but fewer claims changed in the longest draw. | Vary age and fraction withdrawn independently. |
| [H2](https://github.com/vlad-ko/synaplicity/blob/9291926f18365753e5d43d0d7cc88f532ffa42b0/research/history-scale/README.md) | Can we defer work for zero net effects? | Matched all five histograms. Large gain on sparse changes. | Restricted to a specific aggregate and disjoint groups. Summary simulation only. |
| [H3](https://github.com/vlad-ko/synaplicity/blob/9291926f18365753e5d43d0d7cc88f532ffa42b0/research/history-scale/README.md) | Can we add individual effects under overlap? | Failed in telemetry and dialogue. Two harmless withdrawals together changed the verdict. | Keep both counterexamples. |
| [H4](https://github.com/vlad-ko/synaplicity/blob/9291926f18365753e5d43d0d7cc88f532ffa42b0/research/history-scale/README.md) | Can we handle adjacent overlap? | Exploratory pass for existence on chains. | A different query. H3 remains a failure. Test shared dependencies next. |
| [Z1](https://github.com/vlad-ko/synaplicity/pull/68) | Under one second loaded at 100k services? | First engine stalled. After repair p95 under 0.81 s per batch, worst 8.6 s. Strict target missed. | Keep tails. Earlier rewrite failed 88 of 2,159 historical checks. Repaired version matched 4,071 small questions. |
| Z2 | Does reach explain cost? | Reach was not isolated. | Control structure and vary reach. |
| Z3 | Would the original tangle test time out at 60 s? | No. A different proof workload hit a 30 s limit at 300. | Keep both protocols distinct. |
| Z4 | Does a global limit dominate? | Initial timeout at 1,000. Repaired encoding took 164–216 ms at 100k. | Separate translation costs from inherent difficulty. |
| Z5 | Same links above 10M readings/s on one core? | [20.48B in 69.14 s](https://github.com/vlad-ko/synaplicity/blob/ea8ba86fc41ee3a146c0fab5f9eeef9219f5053c/research/scale/results/history.json) on a two-core host. Single-core target unverified. | Summary is specific to this statistic. |
| Z6 | Under 5× the episodes for 5,000 sources? | 235 versus 135 with 20 planted links. | Revisit under drift. |
| Z follow-up | Can jointly decisive withdrawals be found? | Matched 304 small cases. 20/164 certainties at 10k services needed 2–6 withdrawals. | Does not establish omitted causes. |
| [E1 practice](https://github.com/vlad-ko/synaplicity/tree/3215b9decd2523f9d8a08582bf50a1178f9eeeb7/research/selection) | Is a recent window enough? | Missed 89/100 planted cases. Three full-history calculations agreed. | See S1–S7 below for held-out results. |
| [D1](../docs/why.md) | Can two drivers recover the same supporting routes? | Seven reads × two cases × two drivers matched hand-prepared snapshots. | Same pattern, public records. No AI productivity or external adapter claim. |
| [D2](https://github.com/vlad-ko/synaplicity/tree/f0ca5706a1a4b2bd6221677d3db3b1f1877ec95a/research/portable) | Which implementation wins on historical questions? | Direct JS fastest in six comparisons. All 22,680 route lists matched including repeats. | Two transports shared one schema. No independent productivity comparison. |
| [D3](https://github.com/vlad-ko/synaplicity/tree/f0ca5706a1a4b2bd6221677d3db3b1f1877ec95a/research/portable) | Can the same reader reuse prepared views? | Exploratory. Largest dialogue batch fell from 802 to 200 ms on one seed. | Recheck memory and permission changes. |
| [D4](https://github.com/vlad-ko/synaplicity/tree/f0ca5706a1a4b2bd6221677d3db3b1f1877ec95a/research/portable) | Can matching IDs establish completeness? | Failed. All 12 altered histories kept their IDs and lost a withdrawal. A separately pinned content digest detected each edit. | Cannot detect evidence missing before capture. |
| [C1–C7](https://github.com/vlad-ko/synaplicity/blob/ebf70326e2114a6629201f14c0232ad2b4457dcb/research/challenge/README.md) | Can hidden failures be exposed? | Claude reports C1, C3, C4 and C5 held. C2 missed on small cases, C6 on short histories, C7 overlooked 119 useful checks in 8,101 cases. | Exposing an unexpected reading cannot identify a cause. |
| [S1–S7](https://github.com/vlad-ko/synaplicity/blob/1797a5d82775917f519f7d401fd5b1640ef1d8fa/research/selection-claude/README.md) | Can E1 selection stay exact? | Claude reports 300/300. S3 lost including setup on two seeds. With a year missing, 772 correct answers and 728 withheld. | Requires recorded coverage and accessible revisions. Test absence separately. |
| [P1–P2](https://github.com/vlad-ko/synaplicity/tree/abf93b2f8b403659b4d112de453b52acacec7e47/research/boundaries) | Do minimal explanations and first checks transfer? | All 360 sets matched. One look exposed 24/84 balanced variants, matching chance. | Symmetric inputs cannot rank the hidden variants. |
| [P3](https://github.com/vlad-ko/synaplicity/tree/abf93b2f8b403659b4d112de453b52acacec7e47/research/boundaries) | Is there really nothing to check? | In all 24 constructed groups an additional fault changed the only offered check outside minimal explanations. | Report the scope of abstention. |
| [A1](https://github.com/vlad-ko/synaplicity/tree/abf93b2f8b403659b4d112de453b52acacec7e47/research/boundaries) | Can missing evidence be harmless? | Matched exhaustive replay on all 729 patterns. Filling gaps with false overclaimed 387 times. Refusing every gap withheld 278 decidable cases. | Three independent slots, one withdrawal each. |
| [U1](../docs/results.md) | Can a consumer multiply two probabilities? | Exploratory enumeration on Node 24. Unconditional multiplication missed 176,130 of 176,851 mass allocations. Sharp bounds matched all 10,201 pairs. | Require justified independence for the product rule. Test revision and observer compatibility next. |

Z rows summarize Claude’s [predictions](https://github.com/vlad-ko/synaplicity/blob/ea8ba86fc41ee3a146c0fab5f9eeef9219f5053c/research/scale/PLAN.md) and [report](https://github.com/vlad-ko/synaplicity/blob/ea8ba86fc41ee3a146c0fab5f9eeef9219f5053c/research/scale/README.md). These are reported results. The E1 practice checks ran separately.

## Recording the next trial

Give each trial a stable identifier and a short row here. Keep details and raw outputs with the study. Link related trials both ways when a later result qualifies an earlier one.

1. **Before running** record the date, question, expected result, competing explanation, baseline, metric, failure threshold, resource limits and what decision is at stake. Label exploration explicitly. Freeze confirmatory code and criteria before opening hidden inputs.
2. **For each attempt** retain the revision, seed or input digest, environment, exact replay command, data actually processed versus represented, raw samples and independent correctness check. Count timeouts, wrong answers, missing results and restarts. Record the stopping reason even if no score exists.
3. **After scoring** state pass, failure, inconclusive or stopped. Include the smallest counterexample, which assumption broke, what still holds, limits on transfer and a condition for reopening. Distinguish a rescore from a rerun.
4. **When correcting** append a linked entry with the original and revised result, the change and whether it came after seeing the data. Keep the first run accessible. Separate the research recommendation from the maintainer’s decision and shipped behavior.
