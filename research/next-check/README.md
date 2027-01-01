# R8 · Which observation is worth the next check?

January 1, 2027 · Research only. [Frozen plan](PLAN.md) at d6eb2a6a06a482dce9b4ca15821176ee7bb6fd52. [First run](results.jsonl).

Two friends agree to dinner on Friday. Each saves June 12 or June 19. Do the entries match? A shared calendar search tells us only whether either entry says June 19. Reading a personal entry gives that person's date. Each check costs one.

| Budget | Best first check | Greedy | Best fixed set | Adaptive |
|---|---|---:|---:|---:|
| 1 | Search both calendars | 1/4 | 1/4 | 1/4 |
| 2 | Either individual entry | 2/4 | 4/4 | 4/4 |

The search settles the question immediately only when neither chose June 19. A single personal entry never settles it. Together the entries always do. The same construction works for two services and two releases. This is a transfer of structure, with no independent field data. The example demonstrates the value of looking ahead. A fixed pair already suffices here.

## What changes on less regular tables?

Each of 300 synthetic tables has 16 worlds, eight truthful binary checks costing one or two, a budget of three and integer weights from one to five. A leaf scores its total weight if every surviving world agrees on the target, otherwise zero. Divide summed scores by summed weights across tables. These are coverage figures under invented weights. They say nothing about the likelihood of a person's intent.

| Policy | Resolved weight out of 14,338 | Share | Median search ms |
|---|---:|---:|---:|
| Immediate resolution per cost | 6,493 | 45.3% | 0.0064 |
| Best affordable fixed subset | 7,550 | 52.7% | 0.0314 |
| Choose the next check after each answer | 9,524 | 66.4% | 0.0212 |

Adaptive gained 13.77 percentage points over fixed, above the frozen five-point threshold. It won 262 times and tied 38. Its policy space includes the others, so losing would signal a bug. The empirical question is how much it gains. Timing compares these implementations, including different representations. No speed recommendation follows.

For each affordable split, sum the optimal scores of the two smaller sets with cost deducted. Cache by survivors and remaining budget. Stop on agreement or no positive plan. Ties prefer lower cost then input order. Greedy uses immediate gain and may continue through a zero tie. Fixed tries every affordable subset. Replay checks both branching policies. Exhaustive two-level trees agree on all 3,584 four-world tests. An independent repeat of the command reproduced all 306 rows apart from timings.

## Width and failure boundaries

| Available checks | Splits evaluated | One search ms | Resolved weight |
|---:|---:|---:|---:|
| 10 | 188 | 0.092 | 26/50 |
| 100 | 19,203 | 0.575 | 43/43 |
| 1,000 | 493,849 | 9.461 | 50/50 |

Different generated tables, 16 worlds each, two unit checks. Brute force verified the first two widths. A thousand choices here means width, not a thousand layers of reasoning. The bit mask caps this helper at 30 worlds. Larger budgets may exhaust memory. Data retrieval, permissions, source completeness and network costs are outside the measurement. Correlated observations can share outcomes in the table. Unmodeled failures can still defeat it.

Keep a small recommendation with the question, budget, remaining alternatives, method and a reference to the evidence revision. Recompute after each answer. A budget running out leaves the question open. It cannot prove no observation could settle it. Next test deep histories separately and compare useful shortcuts with exact search on small cases.

## Reproduce

Node 24 and Python 3, from this directory. Seeds are the first three eight-digit hexadecimal groups of the plan commit converted to decimal. The summary reads the recorded results. Preserve them.

```sh
timeout 120 node score.mjs 3605736042 111444700 3920939541 > repeat.jsonl
node transfer.mjs
python3 summary.py
```

The timing array order is greedy, adaptive, fixed. The helper changes no production API.
