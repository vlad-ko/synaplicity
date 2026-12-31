# Possibility store: semantics

Version 0.2, 31 December 2026. No implementation is assumed.

**Order invariant.** Recording the same evidence and rules in a different order must not change any answer in the same view. A withdrawal still has to follow the record it targets. Version 0.1 broke this for rules. See [the correction](FINDINGS.md#a-correction-to-version-01).

## 1. What is stored

A **case** has a fixed list of yes/no **unknowns** and an append-only **log**. Every record has an ID, a **branch**, a **revision** (its position in the log) and a **known** time.

| Record | Contents | Effect while in force |
|---|---|---|
| evidence | `says`: a formula over unknowns; optional `occurred` | Rules out every world where the formula is false |
| rule | `for`: a conclusion; `when`: a list of inputs | Supports the conclusion when every input holds |
| withdraw | `target`: an earlier record | The target stops being in force |
| decision | `basis`: a conclusion | None. It marks what a person or agent relied on |

A rule input is an unknown `x`, its negation `!x`, an evidence record `@e` (in force), or an earlier conclusion `=c` (supported). Several rules for one conclusion are alternatives. A rule may use a conclusion or an evidence record that arrives later. Until then that input is not satisfied.

Restoring a record means withdrawing its withdrawal. Nothing is edited or deleted.

An unknown may carry an **introduced** time. No record known before then may mention it, and counts at an earlier moment leave it out.

## 2. Three separations

**Possibility is not probability.** The store says a world is possible or not. It can count worlds, but a count depends on which unknowns were declared: adding one irrelevant unknown doubles it. Counts must never be reported as likelihood. Any count may be taken `over` a chosen list of unknowns, which counts distinct settings of those only.

**Recorded dependency is not causality.** A rule means "someone recorded that these inputs support this conclusion". `deploy -> errors` in evidence is a claim about which worlds are allowed. The store never infers either.

**Three times are kept apart.** `occurred` is when the event happened. `known` is when it became available to the people deciding. `revision` is when it was written here. Only `known` and `revision` affect answers. `occurred` is data for the application.

## 3. Views and worlds

A **world** gives every unknown a value. A **view** is (branch, revision limit, known limit, `aside`, `suppose`). `aside` is a set of record IDs ignored for this question only. `suppose` is a formula added for this question only.

A record is **visible** if it is on the branch (or inherited from a parent before the fork), within both limits and not in `aside`. A visible record is **in force** unless some in-force withdrawal targets it. Withdrawals point backwards, so this is resolved from newest to oldest.

- `W(V)`, the possible worlds: those satisfying `suppose` and every in-force evidence formula.
- `C` is **supported** in world `w` if it has a finite proof there: some in-force rule for `C` whose inputs are all satisfied, where any conclusion among them has its own finite proof. Two conclusions that only cite each other are both unsupported.

| Verdict | Meaning |
|---|---|
| necessary | `W` is not empty and `C` is supported in every world of it |
| possible | `C` is supported in some worlds of `W` but not all |
| unsupported | `W` is not empty and `C` is supported in none |
| contradiction | `W` is empty. Never report "necessary" here, although logic would allow it |

"Unsupported" does not mean false.

**Judging a decision.** Read the revision before the decision, with the decision's own known limit. Time alone is not enough: a result recorded in the same minute would count as a reason for the action that caused it.

## 4. The ten questions

| # | Question | Exact answer |
|---|---|---|
| 1 | Does C hold in everything still possible? | The verdict, \|W\| and the number of worlds supporting C |
| 2 | Under which conditions does C hold? | Every minimal partial setting of unknowns that is consistent with W and forces support for C |
| 3 | What would break it? | For a necessary C, every minimal set of in-force evidence whose removal makes it not necessary |
| 4 | Which independent combinations support it? | For a necessary C, every minimal set of evidence sufficient on its own; and the largest number of them sharing no record |
| 5 | What changed between two views? | Counts of worlds eliminated, reappeared and kept, and each conclusion whose verdict changed |
| 6 | What was still possible then? | Question 1 on a view with a known limit, a revision limit, or both |
| 7 | What survives across these alternatives? | For a list of views, which conclusions are necessary in all, in some, or in none |
| 8 | Why do two views disagree on C? | The in-force records that differ, and every smallest set of them that, switched in the first view, gives the second view's verdict. Both views must share the same `suppose` |
| 9 | How would each observation split the possibilities? | For each candidate, the count of W in each outcome. Outcomes must cover W without overlap or the request is rejected |
| 10 | When did a decision lose its basis? | The verdict just before the decision was recorded, then at each known time onward, the first loss, and any restoration |

For 3 and 4 rules stay in force. Only evidence is removed.

**Property.** Removing evidence can only add worlds and remove support. So "C is necessary" can be lost by removal but never gained. The sets in 3 and 4 are therefore well defined, and each family is exactly the minimal hitting sets of the other. The checker tests this.

## 5. Where the store stops

Question 9 returns the split. It does not rank, recommend, or know whether an observation is affordable or ethical. Question 10 reports a lost basis. It does not say to reverse the decision. Choosing unknowns, writing formulas and judging sources all belong to the application or intelligence layer.

## 6. Not covered

Who knew what. `known` is a single clock, so two audiences need two branches and the shared records have to be entered twice. The Hawaii case shows this is a real gap.

Also missing: values other than yes/no, probabilities, support that depends on the absence of a conclusion, access control, merging branches, concurrent writers and crash recovery.
