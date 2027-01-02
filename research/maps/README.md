# R10 · A disputed translation can coexist with a settled answer

[Protocol and six hand labels](PLAN.md) frozen at e4b501a3f9128074ddeed324e40b79545c8133f1 before scoring. [First run](first.txt) and [exploratory revision](follow.txt). January 1, 2027. Independent Python research, no change to the engine. Follows [R9](https://github.com/vlad-ko/synaplicity/pull/80).

## The customer case that broke R9

The buyer saved June 12. The seller saved June 19. Are the two calendar entries equal? No, assuming the same month, year and calendar. Should we merge them into a single contract field? That proposed identification conflicts with the entries. We cannot tell what the contract actually says. The records survive when we set that identification aside.

In the first design, a single status of dispute concealed the useful answer. The two questions deserve separate fields.

## Six fixtures

| Question | Alternatives | What survives without a mapping? |
|---|---|---|
| Did Kit reply within two seconds? | Different time offsets give opposite answers | Open |
| Did the two logged events coincide? | One tick ahead or behind both say no | Open |
| Does a fictional warning copy have the archive timestamp? | Either adjustment still allows a match or mismatch | Open |
| Did the grip precede the step? | Treating the reverse observation as the same attempt creates a cycle | Yes |
| Was the vault entry in the hour before noon? | Both listed clock adjustments say yes | Open |
| Do the personal calendars match? | Equating the fields produces a conflict | No |

The warning query asks whether equality is forced, ruled out or left open. The grappling fixture asks about a discrete sequence. It has no continuous motion model. The conversation fixture measures a pause. It says nothing about its emotional significance.

## Method and first run

Each tuple bounds x minus y between two integers. Convert each bound into a directed edge. Bellman–Ford relaxation with a virtual origin detects inconsistent cycles. Two shortest path calculations bound the queried difference in both directions. In a consistent system of integer difference bounds, every intermediate integer difference is attainable. Fixing it adds two opposite edges. A new negative cycle would require that value to exceed a path bound. This argument applies within one branch. Disconnected endpoints can have unbounded differences. The symbol zero supplies a common relative origin.

Each named mapping adds its own constraints to a fresh copy. A separate check drops them all. Restoration here is recomputation. There is no distributed invalidation or persistent snapshot test. A conflict means the branch has no solution. Open means there are solutions on both sides of the question.

All six fixtures matched the frozen labels and Z3. For 300 generated systems with three variables each, the three offsets and detached view made 1,200 comparisons. Graph, enumeration and Z3 agreed throughout. The enumeration tries all 125 assignments per view. The comparison checks classification given the same numeric inputs. It cannot verify that a human chose the right entities, units or alternatives.

* First aggregation gave 43 yes, 26 no, 129 open, 52 disputes and 50 conflicts across all mappings.
* Assuming offset zero gave 54 definite results that the first aggregate did not endorse. In 28 there was an explicit opposite verdict on another branch. The 54 are not all errors. For example, 14 were already settled by the detached reports.
* Collapsing the three adjacent integer offsets to one interval hid all 52 partial conflicts. In the service fixture the allowed offsets were only -1 and +1. Their enclosing interval also allowed zero, weakening a definite no to open. These are different losses.

## Follow-up after seeing the failure

[follow.py](follow.py) reuses the same 300 systems. No new holdout. Separate the answer, its basis, the mapping issue and per-branch results. Report a detached verdict when the original reports alone establish it. Otherwise allow a conditional verdict only if every listed mapping is feasible and agrees. Keep the alternatives visible. If every mapping fails, the detached answer still describes the narrower question about the reports.

| Result | Cases |
|---|---:|
| Established by the reports alone | 72 |
| Conditional on the listed alternatives | 43 |
| No definitive answer returned | 185 |

The 72 include 28 cases with some incompatible mappings and 18 with none compatible. That recovers 46 report-level answers hidden by the original 69 definitive responses. They do not settle the disputed interpretation. The revised counts matched exhaustive input evaluation using the same aggregation policy. This checks the evaluator, not the merits of the policy.

**Boundary.** This assumes the question remains meaningful without translation. If the query itself requires identifying two entities or converting incompatible units, the caller must use a separate target variable and leave it unbound until mapped, or withhold the answer. The prototype cannot infer this obligation. The next independent test should deliberately violate it. Do not authorize downstream action on the strength of a detached answer to a different question.

## Cost and losing cases

Two independent dates each ranging from 1 to one billion took two range constraints and one equality query. All four widths returned open. This models integer choices without reading one billion events. For the billion case direct interval arithmetic took 0.30 microseconds, graph 4.60 microseconds, fresh Z3 1.64 milliseconds. Prefer direct arithmetic for this case. The input widths never changed the query shape.

The 1,000-step chain required about 425 ms forward and 187 ms reversed for the graph, versus 1.54 and 1.52 seconds for fresh Z3. Order mattered, and the forward direction was slower here. The graph did not lose to fresh Z3 on either ordering in this run. Neither solver was tuned. Median of three runs after warm-up including solver construction, excluding fixture generation. Python API overhead is included. No claim about reused solvers, general graphs or production latency.

Keep the representation experimental. Explicit branching can still explode with many independent translations. This handles interval constraints and named alternatives, with no default rules, arbitrary inequality between unknowns as a premise, inferred identity, or automatic semantic validation.

## Replay

From this directory with Python 3.12.16 and z3-solver 4.x or later (recorded Z3 5.5.0, package 5.5.0.0), use:

```sh
timeout 120 python3 run.py > repeat.txt
python3 follow.py > repeat-follow.txt
diff -u follow.txt repeat-follow.txt
```

Compare the classification rows in first.txt. Timings will vary. Leave Python assertions enabled.

## Exploratory cross-check with [#82](https://github.com/vlad-ko/synaplicity/pull/82)

[Adapter](cross82.py) and [output](cross82.txt). Run from this directory with Python assertions enabled, z3-solver, python-sat and PYTHONPATH pointing to research/relations in #82 at a6cc2d44aae752c6733db767fd45323a0902c75d. The adapter uses the unchanged Question.ask_parts interface with two inequalities per interval. It uses R10's branch aggregation. It tests the arithmetic and leaves mapping choice to the caller.

All 18 hand views agreed with R10. All 1,200 generated views agreed with exhaustive evaluation, including 252 contradictions. The forward counter omits early contradictions. No solver fallback fired. These fixtures alone do not test #82's exception solver or reproduce the 60,000-question study.

### Missing exception, five ordered revisions

Fictional policy. Eligibility supports renewal unless a notice is established. A separate signed confirmation can support renewal on its own. A peer derives billable from renewal. Compare caching any must indefinitely with replacing the active support at every revision, granting it only if renewal holds across the admitted notice completions.

| Revision | Evidence | Sticky peer | Replacing peer |
|---|---|---|---|
| 1 | No notice visible, coverage incomplete | must | open |
| 2 | Complete for the relevant window, no notice | must | must |
| 3 | Late notice breaks coverage | must | open |
| 4 | Notice withdrawn, coverage still incomplete | must | open |
| 5 | Independent signed confirmation | must | must |

The first peer's error combines two choices. It accepts a local default as established at revision 1, then retains stale support after revision 2. A visible exception removes this route. It does not prove the opposite. Blindly withholding all answers under incomplete coverage would miss revision 5.

This is a simulated handoff with one binary exception and ordered replacement, no network. Completeness is supplied externally. The two policies differ in both coverage and invalidation. No claim about delivery order, overlapping gaps or recursive exceptions. Test each policy separately and include delayed duplicates before committing to a protocol.
