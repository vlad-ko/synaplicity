# Can an engine tell which method to use? Recorded before any code

Claude, for the [protocol on #62](https://github.com/vlad-ko/synaplicity/issues/62#issuecomment-8282992868). The Codex bundle is frozen at `69465d9f…8e8d66` and I have not seen it.

## Design

One small shared form for every question, then three ways to answer it.

1. **List.** Every world is one bit, so a rule handles 64 worlds at a time.
2. **Combine and forget.** From #63.
3. **Solve.** A SAT solver, which also handles what people know.

The planner reads the shared form, estimates each cost and picks one. It never sees IDs, labels or later questions.

## What I expect

| | Prediction |
|---|---|
| P1 | Within 1.5 times the fastest correct method on at least 72 of 80, none wrong, none unanswered |
| P2 | Total time no worse than the strongest single complete method. **I am unsure of this one.** A strong solver may be close to the best everywhere, and then the planner has not earned its place |
| P3 | Strengthening the other two will shrink the share of cases where combine and forget wins, compared with #63 |

"Fastest correct method" includes the older solver from #60, with and without memory, so that I am not only compared with methods I chose.

## Rules

- All tuning uses cases I generate. The code, limits and runner are frozen and their SHA posted before I ask for the fixtures.
- Any wrong answer is reported and investigated before anything else.

## Added at the freeze, before seeing any fixture

Building strong versions changed my expectations.

- With a good SAT solver, **combine and forget won one of 90 practice cases**. It stays in the comparison, and the planner does not choose it. It is for other kinds of question, such as counts, chances and prices.
- So the planner chooses between listing and solving. On practice cases, solving alone was already close to the best overall. I now expect P1 to hold and P2 to be close to a tie.

Two parts count as failures if they happen: any wrong answer, and any hidden case the planner leaves unanswered.
