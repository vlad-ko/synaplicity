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

## Recording the next trial

Give each trial a stable identifier and a short row here. Keep details and raw outputs with the study. Link related trials both ways when a later result qualifies an earlier one.

1. **Before running** record the date, question, expected result, competing explanation, baseline, metric, failure threshold, resource limits and what decision is at stake. Label exploration explicitly. Freeze confirmatory code and criteria before opening hidden inputs.
2. **For each attempt** retain the revision, seed or input digest, environment, exact replay command, data actually processed versus represented, raw samples and independent correctness check. Count timeouts, wrong answers, missing results and restarts. Record the stopping reason even if no score exists.
3. **After scoring** state pass, failure, inconclusive or stopped. Include the smallest counterexample, which assumption broke, what still holds, limits on transfer and a condition for reopening. Distinguish a rescore from a rerun.
4. **When correcting** append a linked entry with the original and revised result, the change and whether it came after seeing the data. Keep the first run accessible. Separate the research recommendation from the maintainer’s decision and shipped behavior.
