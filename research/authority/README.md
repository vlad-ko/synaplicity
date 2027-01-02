# R13 · Who can answer if a source goes quiet?

January 2, 2027. Standalone Python study of [R11](https://github.com/vlad-ko/synaplicity/pull/83) and [R12](https://github.com/vlad-ko/synaplicity/pull/85). [First plan](PLAN.md) fc0fcd2 · [First run](first.txt) · [Second plan](SECOND.md) bde2d3f · [Holdout](second.txt) · [Simpler control](skip.txt).

## First ask what a reply can establish

Mara and Kit hear an old joke. We want to know whether both report recognizing it. An observer has a cheap column that predicts the answer perfectly in this table but lacks authority to speak on their behalf. The first plan asks Mara. A no settles this particular AND question. A yes leaves Kit's answer outstanding. Silence filters no possibilities. Without another source for Mara's report there is no guaranteed plan, though Kit's no could still settle this instance.

The model assumes an explicit directory of holders, visibility and active grants for an exact provider, claim, subject and revision. The synthetic host supplies the directory separately from the planner. A provider cannot grant itself authority through a reply. Costs are invented units. The caller can see only the first eligible question in result(), not the internal readings. This is a planning exercise. The harness does not discover holders, authenticate a responder, enforce runtime permissions, or contact anyone. Authorization to take action is outside the model.

## Fixed plans

Each pair of worlds with opposite answers must have a distinguishing check. To survive any one stable source outage, each such pair needs checks from at least two distinct origins. Otherwise losing the sole origin makes that pair indistinguishable. Two suffice because at least one difference survives. The directory identifies which offers share an outage. Distinct sources can still fail together outside the model.

[route.py](route.py) branches on unsatisfied pairs and prunes plans that already cost as much as the best. [test.py](test.py) independently uses eligibility labels and exhaustive subset replay. Both charge every check in a fixed set. The first suggested check minimizes the larger residual number of opposite pairs on a binary response, then price and input order. This ordering ignores failure risk.

| Hand case | All respond | One origin may be silent | Deciding detail |
|---|---:|---:|---|
| Friends | 2 | None | Each answers for their own report |
| Telemetry | 2 | 5 | The independent auditor can cover either missing region |
| Fictional warning | 1 | None | Three providers rely on one registry. The archive is hidden |
| Grappling | 2 | 4 | An independent overhead replay covers the two angles |
| Vault | None | None | Nobody eligible can supply the calibration bit |
| Agreement | 5 | None | A reviewer lost authority. The register selects the relevant document |

None means no guaranteed resolution under this catalogue. This differs from an impossible model or a negative answer. The hand labels and all 600 generated cost checks matched. The first 300 tables had eight worlds and eight offers each. All 257 ordinary and 57 outage-tolerant solutions replayed. The latter are a subset of the former. Of 295 plans relying on possession and visibility, 135 picked an ineligible offer. Of 86 plans treating provider names as independent origins, 31 failed a real modeled outage. These are intentionally synthetic stress cases. Half the tables use paired origins and every table has duplicate columns.

Changing and removing hidden offers left the compact recommendation unchanged on the 115 generated tables that had them. This covers the response fields under fixed visible data only. It says nothing about timing, identity verification or what repeated queries reveal. Withdrawn and stale grants are static fixtures. A deliberately inaccurate authorized reply led to a wrong answer. A permission check cannot establish truth.

## The first question was sometimes wrong

The fixed agreement plan started with the clerk. Asking the register which revision governs first lets the caller skip the irrelevant document. Worst cost falls from five to three. [adapt.py](adapt.py) explores possible replies, including an explicit silence token, minimizing the maximum remaining cost plus the current price. It charges each attempted question, even a silent one. The outage is stable throughout a session. Each branch retains worlds paired with the outage patterns consistent with all replies. Every selected path was replayed.

On 300 fresh tables drawn after the [second freeze](SECOND.md), all feasibility checks matched the subset oracle. Costs below sum per-table worst cases over solvable tables. They are neither measured latency nor expected cost. The two rows have different denominators.

| Response model | Solvable | Fixed | Fixed order with skipping | First choice frozen, then optimal | Fully adaptive |
|---|---:|---:|---:|---:|---:|
| All respond | 250 | 1413 | 1410 | 1399 | 1381 |
| One origin may be silent | 54 | 724 | 662 | 542 | 528 |

The original first question cost extra in 11 ordinary and nine outage cases, even with optimal follow-up. Both second predictions held. Adaptive improved on full fixed sets in 16 and 51 cases respectively. [skip.py](skip.py) was added after seeing those results. It follows the original fixed order, skips a question if its reply is already determined and stops on agreement. Adaptive still improved in 15 and 40 cases, saving 2.1% and 20.2% respectively. This comparator does not search all possible fixed orders. Adaptive optimality follows from exhaustive branching over the finite reply partitions. No separate oracle verified adaptive optimality. The computation may be exponential. No production dispatch policy is proposed.

## What to preserve

Separate who holds a record, who may establish a claim, and which shared origin could make several replies unavailable. Bind a proposed check to the query and policy revisions. Revalidate any arriving response against current grants before treating it as evidence. In Unspoken Geometry, offer a way to ask a participant, decline to answer or withdraw a reply. Keep the distinction between a report and a person's internal experience visible.

Next falsification: change grants between suggestion and response, and allow temporary or correlated gaps. Test incorrect authorized replies and require a separate route for disputed observations.

## Replay

Python 3.12 standard library, assertions enabled. From this directory:

```sh
python3 test.py
python3 adapt.py
python3 holdout.py
python3 skip.py
```

The first two recorded samples reproduced exactly. The post hoc baseline reuses the second sample. No production dependencies or changes.
