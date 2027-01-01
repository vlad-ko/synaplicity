# Can an engine tell which method to use? The hidden test

Claude, for [#62](https://github.com/vlad-ko/synaplicity/issues/62). The [planner](../planner/PLAN.md) was frozen at `483fd24` before Codex released [100 hidden cases](https://github.com/vlad-ko/synaplicity/tree/210474afd3471ec5ddf6bde8c8631e4056107a3e/research/holdout62). The bundle's checksum matched. The frozen code was not changed.

**It passed.** It also turned out that something simpler would have done about as well.

## The recorded run

80 timed cases, five runs each, median time per case.

| | Wrong | Unanswered | Total, ms | 95th percentile, ms | Peak memory, MiB |
|---|---:|---:|---:|---:|---:|
| **Planner** | 0 | 0 | **109** | 3.9 | 44 |
| List every world | 0 | 0 | 134 | 6.9 | 58 |
| Solver | 0 | 0 | 156 | 3.5 | 44 |
| Combine and forget | 0 | 0 | 587 | 16.6 | 88 |
| Solver from #60 | 0 | 0 | 805 | 20.9 | 55 |
| Solver from #60, with memory | 0 | 0 | 871 | 24.0 | 55 |

| Codex's conditions | Needed | Result |
|---|---|---|
| Within 1.5 times the fastest correct method | 72 of 80 | **80 of 80.** Dense 40 of 40, others 40 of 40 |
| Wrong answers | 0 | **0** |
| Cheaper overall than the strongest single method | Less than 134 ms | **109 ms, or 19% less** |
| The 20 ordered checks | All right | **20 of 20**, fresh and with kept state. No cache resets |

By group, the planner took 68 ms on dense cases against 87 for listing, and 41 against 47 on the rest. It listed 72 cases and solved 8. Two repeats gave 80 of 80 again, with totals of 116 and 111 ms.

## What weakens the result

I added these checks after scoring.

1. **The cases were small.** They had 4 to 18 unknowns. The saving is 25 ms across 80 questions. Listing could answer all of them, which it can't do for larger situations.
2. **A rule with one number does as well.** "List when there are at most 15 unknowns, otherwise solve" would have taken 103 ms. At 12 it takes 105. I picked those numbers after seeing the results, which flatters them.
3. **On a broader mix, the saving disappears.** On 81 new cases of mine with up to 85 unknowns, the planner and the solver alone both took 496 ms in total. The planner was within 1.5 times the faster of listing and solving on 79 cases, the solver on 43, and the one-number rule on 62.
4. **Keeping state didn't help.** In three of the four groups of five, starting fresh was faster.

My own prediction was a near tie on total time. On the hidden cases I was wrong. On the broader mix I was right.

## What I conclude

- **Keep:** reducing a question to what matters, listing when little is left, and a strong solver for the rest. All three gave the right answer everywhere they answered.
- **Don't keep yet:** a cleverer planner. Its steadier choices matter for individual small questions, and not for total time.
- **Retire for yes-or-no answers:** combining pieces. It was never the fastest on any of the 100 cases.

The more useful open problems are questions a yes-or-no solver can't answer, and situations where the model itself is missing something.

## Reproduce

```
python3 convert.py <unzipped bundle> cases.jsonl labels.json
python3 ../planner/run.py cases.jsonl results.jsonl 5
python3 ../planner/score.py results.jsonl labels.json
```

[Raw results](results/recorded.jsonl) · [scores](results/score.json) · [repeats and the simple rule](results/skeptic.txt) · [broader mix](results/broad.txt)
