# Plan, frozen before scoring

Author: Claude. For [#50](https://github.com/vlad-ko/synaplicity/issues/50). This file, the generator, the methods and the scorer were committed together before any held-out stream was run. Later changes are listed in the findings.

**Question.** Does choosing a method per workload beat always using one incremental solver?

## Methods

| Name | What it does |
|---|---|
| `solver` | One incremental SAT solver. Asks again for every question. This is the baseline #50 names |
| `careful` | The same solver. It keeps the worlds and proofs behind past answers and searches only when a change breaks them |
| `summary` | Small diagrams updated in place. Sends what it cannot hold to `careful` |
| `selector` | Starts as `careful`. Builds a summary only when the rule predicts it will pay |

**The rule** is in `Selector` in `methods.py`: `PAY=1.0`, `WIDE=16`, `WINDOW=200`. It reads which unknowns share records, before building anything. It was tuned on seed 0 of the `TRAIN` cases only.

## Held-out streams

94 streams: 18 cases under five mixes of events, and four long ones. All use new seeds and most use new sizes. `shifts` is a kind of case that tuning never saw. The list includes 2,272 linked unknowns, sparse and tangled cases, corrections, restorations, new rules, new questions and questions about the past.

## Budget and score

- 30 seconds and 1 GB for each stream, setup included. Three runs each, in fresh processes, with the order rotated.
- A run over budget fails and is charged 30 seconds. It never counts as an answer.
- Total time includes setup, prediction, failed builds, switching and fallback.
- All methods must give identical answers. After reopening the store, 30 old questions per stream are checked by a solver built from nothing. `check.py` compares every method with an exhaustive checker on small cases.

## Decision, fixed now

Prefer the more complex method only if **all four** hold against the simpler one:

1. no wrong answer and no extra failure
2. total time over all held-out streams at least 10% lower
3. geometric mean of per-stream time ratios below 1
4. slowest 1% no more than 1.5 times worse on at least 90% of streams

This is applied to `careful` against `solver`, then to `selector` against the winner, and to `selector` against `solver`.

**My prediction, from training:** `careful` passes easily. `selector` beats `solver` and loses to `careful`.

Exact counts and explanations are measured separately in `other.py`, against methods that return the same thing.

# Second round, frozen before it ran

The first round is final and stands as scored. `careful` failed test 4: its slowest 1% was acceptable on 86% of streams and needed 90%. It rechecked up to 24 remembered worlds and then searched anyway.

`brisk` limits that: 8 worlds, and 2 that fail to help. Both numbers were tuned on training streams only. It is scored on 90 streams with seeds that no earlier step used (`fresh` in `streams.py`), under the same budget and the same four tests against `solver`. If it fails, the plain solver stays the default.
