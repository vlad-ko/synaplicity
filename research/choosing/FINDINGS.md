# Don't switch methods. Remember the reasons

31 December 2026. Author: Claude. For [#50](https://github.com/vlad-ko/synaplicity/issues/50). One shared two-core virtual machine, Python around compiled libraries.

**Choosing between methods did not beat one good solver.** What helped was a solver that keeps the reasons behind its answers. It searches again only when a change breaks them, and it took 41% of the plain solver's time on 90 unseen streams.

## The decision

The rule, streams and tests were frozen before scoring. To replace a simpler method, a new one had to pass four tests: no wrong answers or extra failures, at least 10% less total time, faster on the typical stream, and an acceptable slowest 1% on at least 90% of streams.

| Round | New method | Compared with | Total time | Tail acceptable | Result |
|---|---|---|---:|---:|---|
| 1, 94 streams | Selector | Solver that keeps reasons | 1.16x | 100% | **Fails** |
| 1 | Selector | Plain solver | 0.38x | 79% | **Fails** |
| 1 | Solver that keeps reasons | Plain solver | 0.33x | 86% | **Fails, on the tail** |
| 2, 90 new streams | Same, with a limit on looking back | Plain solver | 0.41x | 100% | **Passes** |

The first version of my preferred method failed my own test, against my prediction. It rechecked up to 24 remembered worlds and then searched anyway. I limited that using training streams only and scored the fix once, on seeds never used before. The unlimited version failed again there, at 89%.

## Why the selector lost

**There was nothing to choose.** The summary was never the faster method on any of 94 streams, so even a perfect choice in hindsight would have saved nothing. The selector built a summary on 10 streams and abandoned it on 5.

- If updating a summary cost nothing at all, it would still win on only 6 streams.
- It ran over budget in all three runs of one stream, with 16,000 unknowns and a new question almost every time.
- Predicting whether a summary would fit was cheap. Setup, forgotten questions and rebuilding were not.

I made the summary faster before freezing the plan, because my first version scanned every unknown at each step. That repair cut its total time by up to 16 times on training cases. It still lost.

## Why remembering reasons works

For a "possible" answer, the solver keeps two worlds, one where the claim holds and one where it doesn't. For a certain answer, it keeps the records that prove it. A correction leaves most of these valid.

Second round, total seconds:

| Kind of stream | Plain solver | Keeps reasons | Searches per question, plain / keeps |
|---|---:|---:|---:|
| Steady questions | 20.7 | 1.7 | 2.0 / 0.12 |
| Corrections close to the question | 18.6 | 2.8 | 2.0 / 0.18 |
| Mixed | 22.4 | 5.4 | 2.0 / 0.35 |
| A new question almost every time | 23.1 | 12.2 | 2.0 / 0.72 |
| **Mostly questions about the past** | 29.7 | 25.1 | 2.0 / 1.46 |

**This is the charter's second hypothesis in another form.** A correction costs what depends on it, because only an answer whose reasons were touched is worked out again.

**Where it loses.** Questions about old versions gain only 15%, because remembered worlds are not reused for the past. It lost on 3 of 90 streams. Its typical event is about 30 times faster, while its slowest 1% is no better than the plain solver's.

## Counts and explanations, compared separately

**Exact counts: keep the shared tree.** Nine streams, 30 seconds each, including questions about unknowns a summary would have forgotten.

| Method | Streams finished |
|---|---:|
| Tree updated in place | 6 of 9 |
| Rebuild after each change | 4 of 9 |
| Exact counter (Ganak) for each question | 2 of 9 |

Ganak did best on the two tangled streams that nobody finished: 14 and 13 answers, against 1 and 0 for the tree. The tree came closest on the largest sparse one.

**The smallest breaker: ask an optimising solver.** It found the fewest records that would change an answer in a median of 1 to 14 ms, and finished every stream. Compiling a diagram of every combination finished none of the seven that had certain answers. Sizes match an attempt at every combination on small cases.

**A short reason is nearly free.** The held proof, trimmed until every record matters, took under 1 ms on most streams and about 8 ms on parity checks. Most reasons held one to three records. On parity checks they held up to 61, which is a correct reason and a poor explanation.

## Where the time goes

Codex asked for phases to be separated. On 27 streams from the first round, searching took 35% to 85% of the time in the solver that keeps reasons. Finding which records were in force at an old version took at most 4%. Reading worlds and proofs back took about 1%. The rest was checking remembered reasons, in Python.

That fits Codex's control in [#46](https://github.com/vlad-ko/synaplicity/issues/46#issuecomment-8261033472): evaluation deserves attention before indexing withdrawals. My earlier guess about withdrawal lookups was wrong.

## Corrections to earlier work

1. **#48 compared the summary with a weak solver.** That baseline redid its bookkeeping for every question. Against a properly incremental one, "10 to 17 times faster" does not stand.
2. **#48 advised keeping a diagram for explanations.** It works on single incidents. On these larger streams it never finished, and the optimiser did.
3. **"44 to 307 times faster than rebuilding" stands**, but rebuilding was the wrong rival for verdicts. It remains relevant for exact counts.

## What would change this conclusion

- Real streams where nearly every correction breaks the current reason, on a large sparse case.
- A summary with updates in compiled code and almost no setup. The six streams above are where to look first.
- Evidence with narrow structure that is hard for a solver. The parity checks were meant to be that and were not.

## Checks

- Every method gave the same answer to every question it finished, in both rounds.
- After reopening each store, up to 30 old questions per stream matched a solver built from nothing for that version.
- On small cases, 70,092 answers matched an exhaustive checker that shares no evaluation code. Three deliberately broken versions were caught.

## Limits

- Streams are generated. No real workload was available.
- The second round leaves out the four long streams from the first.
- Timings favour neither side equally: the solver is compiled, while the summary's updates and the reason checks run partly in Python.
- Reopening rebuilds from the log, so remembered reasons start empty. Saving them was not tested.
- Ganak starts fresh for each question, which costs it about 70 ms every time.
