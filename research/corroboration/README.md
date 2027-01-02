# R14 · Authorized sources can share a mistake

January 2, 2027. Independent, synthetic Python research following [R13](https://github.com/vlad-ko/synaplicity/pull/86). [First protocol](PLAN.md) 2938d66 · [Results](first.txt) · [Second protocol](FOLLOW.md) cd95e94 · [Follow-up results](follow.txt) · [Exploratory control](echo.txt).

## The case worth keeping

Five sources disagree, four against one. If each source can fail only separately and at most one failure is allowed, the majority is the only possible answer. Now give the four a shared cause of error. One failure could explain the four, or one could explain the fifth. Both answers fit. The responsible verdict becomes open. The minority has not been proved correct.

This change requires no edits to the five reports. It changes the assumptions about how they might fail. A result needs the dependency model and fault budget that justified it. Permission to report a fact is checked upstream in this study. No identity or authorization enforcement is implemented.

## What we computed

For each candidate Boolean answer, take the reports disagreeing with it. Each gives a set of possible faults. Find a smallest set touching every such report, a form of [model-based diagnosis](https://www.sciencedirect.com/science/article/pii/0004370287900622). A fault can corrupt any subset of its dependents. A candidate survives if its minimum is within budget. Return open if both survive, conflict if neither survives. A conflict challenges the combined assumptions. The smallest explanation is one possibility. It is neither a probability nor an accusation.

[check.py](check.py) uses recursive search and memoization. A separate oracle enumerates every fault subset and checks remaining readings. All six [hand cases](cases.json) matched. On 300 generated dependency graphs with three budgets each, 900 original states and 5,400 withdrawal states agreed with enumeration. Adding a copy preserved both minima and verdict in 5,400 checks. Restoring the removed report also recovered each result. These are pure recomputations, with no distributed update or scale claim.

| Hand case | Minimum faults if false / true | Verdict with at most one fault |
|---|---|---|
| Friends, did Mara use the phrase? | 1 / 1 | Open. Two accounts disagree about the same words |
| Services, did east get the release? | 1 / 2 | No. Three reports share a feed |
| Fictional warning, was a flag logged? | 1 / 0 | Open despite three agreeing screens |
| Grappling, visible grip in the first frame? | 2 / 0 | Yes. No single modeled fault covers all three |
| Vault, entry before noon? | 2 / 2 | Conflict. Neither answer fits |
| Agreement, selected date June 12? | 1 / 2 | No under the declared mapping dependencies |

Two channels that may share an error can agree without settling the question. Two distinct singleton origins that agree do settle it at budget one. If they split, a third distinct singleton settles the split for either reply. The friends case concerns words, never intent or how someone felt.

## Frozen run

Five original reporters plus four copies of the first. Report majority therefore always follows the first source. Origin voting gives each original one vote. Historical voting uses one weight per original, log((correct+1)/(wrong+1)) on 200 independently labeled training episodes per seed. All weights are frozen. Every regime below has 3,000 trials. The linked and hidden rows are the same episodes viewed with different assumptions.

| Regime | Report errors | Origin errors | History errors | Bounded errors | Bounded conflicts |
|---|---:|---:|---:|---:|---:|
| Stable | 30 | 154 | 32 | 10 | 801 |
| First reporter drops from 99% to 10% | 2696 | 741 | 1879 | 136 | 1820 |
| Three wrong together, link known | 3000 | 3000 | 3000 | 0 | 0 |
| Same reports, link omitted | 3000 | 3000 | 3000 | 0 | 3000 |
| At most one faulty original | 543 | 0 | 0 | 0 | 0 |

All other outputs were correct. There were no open outcomes in this table. The voting baselines always answer. The bounded rule often withholds and can still be wrong when multiple independent errors occur. Raw error counts must be read alongside coverage. In stable conditions report voting happened to win among the forced-answer methods because the copied source was unusually good. Independent labels here are simulated truth. This setup is deliberately extreme.

**Failed prediction.** I expected a wrong decisive answer after hiding the common fault. With a 3–2 split, each side needs more than one separate error. Every such case raised a conflict. We retained that result and froze a wider sweep before running it.

## When the warning disappears

[follow.py](follow.py) checks every affected subset, both labels, both link models and zero to two extra unaffected reports. It matches enumeration throughout. With the link hidden, two or three wrong reporters trigger conflict. Four or five make the wrong answer look settled. With the link recorded, four or five leave both possibilities open. With four affected, one further unaffected independent check suffices under the corrected model. With five affected, it takes two. This is a constructed threshold under a one-fault budget. Additional checks alone can still fail when their underlying dependency is missing.

## Learning through drift

Three new seeds. Each uses 500 stable and 500 shifted episodes after training. Rolling policies use the latest 40 available labels, initially drawn from training. Test labels arrive 20 episodes late. The sparse policy sees a random 10% sample (300 released by the end across all seeds). The pseudo-label control substitutes majority votes on unaudited episodes. Negative log odds can reverse a reporter whose recent accuracy falls below half.

| Policy | Errors in 1,500 stable | Errors in 1,500 shifted |
|---|---:|---:|
| Frozen history | 16 | 1196 |
| Majority by origin | 87 | 341 |
| Rolling with sparse audits | 23 | 333 |
| Rolling with every label | 25 | 149 |
| Rolling with majority substitutes | 48 | 184 |

Both pooled predictions held. Sparse audits barely improved on simple majority after drift and lost to it on one seed. The pseudo-label control did surprisingly well during this particular shift. [echo.py](echo.py) therefore reuses the same shifted sample and audit schedule while adding correlated errors to three reporters. This is post hoc. At a 50% injection probability the pseudo-label policy made 986 errors versus 496 for sparse audits. With the trio always wrong it made 1,500 errors versus 412. No claim about a universal audit rate or field calibration follows.

## Implications and replay

Preserve the disagreement, one example diagnosis per side, a reference to the dependency assumptions, and the separate historical estimate. Test whether changing the assumptions flips the answer. Use historical reliability to propose independent checks. Automatic promotion to established evidence remains unsupported. Named origins are insufficient when different origins share a fault.

Run in this directory using Python 3.12.16 with assertions enabled. No packages required.

```sh
python3 check.py > repeat.txt && cmp repeat.txt first.txt
python3 follow.py > repeat-follow.txt && cmp repeat-follow.txt follow.txt
python3 echo.py > repeat-echo.txt && cmp repeat-echo.txt echo.txt
```

All three outputs reproduced. The first implementation crashed sorting mixed numeric and text fault IDs. The wider sweep exposed the same mistake in the separate oracle. Both now sort by representation. [First failure](failed.txt) and [oracle failure](failed-follow.txt) preserve the reproductions. This is small, binary, hand-scoped research. It assumes the claim has one correct value, audited labels are accurate, and possible faults are declared. Next challenge those assumptions with delayed corrections to audits and disputed origin links.
