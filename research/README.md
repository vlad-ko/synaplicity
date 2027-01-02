# What changes when one thing changes?

Record each research trial in the [experiment register](EXPERIMENTS.md), including failed assumptions, stopped runs and follow-ups that use a different question. Keep original measurements accessible.

**Make exploring the consequences of a change as familiar as looking up a record by ID.** We want a developer to ask what still holds, what becomes possible and what remains unknown. A reviewer should be able to follow each answer back to the evidence available at the time.

Imagine three screens carrying the same warning. Discovering that all three copied one message changes how much independent evidence we have. It changes nothing about the event itself. That distinction matters most while someone still has time to question a conclusion.

This is a research goal. The [storage charter](../docs/charter.md) describes the current contract. [Issue #58](https://github.com/vlad-ko/synaplicity/issues/58) is where we compare proposals.

Start with the [decision history](../CHANGELOG.md) for the current direction or the [January retrospective](2027-01-01.md) for the evidence and corrections. The [December handoff](HANDOFF.md) preserves the earlier recommendations.

## What might be common

Our working hypothesis is that **we can describe a change once, follow its consequences through time and explain where plausible outcomes diverge**. The hard part is deciding which relationships survive the change.

| Change | What stays fixed | What to recalculate |
|---|---|---|
| Learn that three reports share a source | The messages people received | How many independent origins are recorded |
| Learn today that the porch light was already on a timer | The words and the reader’s original knowledge | Which interpretations the new information supports |
| Move a hip two centimeters earlier in a sequence | The starting position and modeled constraints | Which responses and later positions remain reachable |

The first two change our knowledge. The third changes an action in a model. If we replay the original opponent’s response as inevitable, we may erase the most interesting consequence. If we let a late discovery rewrite what someone knew yesterday, we misrepresent the decision. A shared interface has to preserve that difference.

For each comparison, pin the revision, time of knowledge, permitted view and model version. Identify the proposed change, the question and the time horizon. Show a path to each materially different outcome. Name the missing evidence or rule when the model cannot decide. A failed search, contradictory assumptions and an open question deserve distinct answers. Counting branches alone gives no probability.

Applications supply observations, domain constraints and the meaning of an outcome. Test how much of branching, propagation, uncertainty and explanation the engine can handle once for everyone. Keep a list of every custom function the examples still need. Three separate simulators behind one method would fail this test.

## Four problems to keep in view

| Problem | What it can teach us | Test that could expose a mistake |
|---|---|---|
| Public warnings and consequential decisions | Shared origins, conflicting accounts and what each person knew | Replace a copied report with an independent one. Test both unjustified confidence and dismissal of genuine evidence. Unknown origins must stay unknown. |
| Observability | An inactive relationship can become decisive | Remove fast readings during a mixed rollout. A slow service can emerge. Restore them and replay the earlier answer. |
| Unspoken Geometry | History changes interpretation while the words stay fixed | Give only one reader an earlier exchange. Keep both accounts, cite the words and check that the other reader’s view reveals nothing private. |
| Jiu-jitsu | A small intervention can change later choices across several dimensions | Vary position, timing and the partner’s response independently. Include a case where the adjustment matters only three moves later and one where it makes no difference. |

**Keep historical reconstruction and fictional experiments separate.** The [Hawaii replay](possibility/cases/hawaii.json) studies competing accounts of a false alert. The three screens are invented. The [replay corrections](possibility/FINDINGS.md) show how a later outcome slipped into the reasons for an earlier decision. Use offline fixtures. We have no evidence that the prototype would have prevented an alert. The movement case is a proposed toy model. No experiment here predicts a person’s intent or response.

## Scenarios worth returning to

Use these as tests of transfer. A narrower result still belongs here if it teaches us where an idea stops working.

- **Independence.** The [station clock](../docs/walkthrough.md), [witness and camera](../docs/witness.md) and [copied storefront report](https://github.com/vlad-ko/synaplicity/issues/46) ask how many reasons survive the loss of one origin. Try a withdrawn DNA result, a paper repeated by several agents or two suppliers using the same subcontractor.
- **Knowledge at the time.** The [AWS and Cloudflare replays](possibility/README.md) and [four-role incident](https://github.com/vlad-ko/synaplicity/issues/21) ask which explanations were available before the outcome. Revisit the unopened envelope, a report about the wrong building and a decision whose last premise expires months later.
- **Meaning across encounters.** Return to the [conversation studies](https://github.com/vlad-ko/unspoken-geometry/blob/main/docs/journal.md). Follow “Okay,” the missed joke and its repair, the porch light, the timer, a pause between old friends or strangers, and private context in a group. Keep both readings of “take your time.” Use repeated words as a control. Turn spatial interactions off and measure whether geometry helped retrieve an earlier line or simply helped someone see it.
- **Consequences that outlast a cause.** In [the negotiation](https://unspoken-geometry.vercel.app/position.html), withdrawing a staffing report cannot bring back a reservation released earlier. Compare that with changing the booking itself. Try the same distinction with a rollback and the later discovery of a faulty probe.
- **Adaptation.** Explore strength, decay, dormancy, reactivation and newly discovered links. Separate changes in modeled relationships from changes in retrieval cost. Reading an accusation frequently adds no evidence. Recheck the same answers after cache eviction, branch changes and reopening.

## What the experiments leave open

| Evidence | What to carry forward |
|---|---|
| [Possibility research](HANDOFF.md) and [solver comparison](https://github.com/vlad-ko/synaplicity/pull/52) | Ask across alternatives. Measure verdicts, counts and explanations separately. A good method for one can fail on another. |
| [Telemetry](https://github.com/vlad-ko/synaplicity/issues/53) and [emerging conclusions](https://github.com/vlad-ko/synaplicity/pull/55) | Keep enough detail to revisit a failed rule. Distinguish raw readings from stored evidence, and changes from full results. |
| [Cache experiment](https://github.com/vlad-ko/synaplicity/pull/56) | Protecting repeated reads helped during scans and hurt when attention shifted. Keep both workloads. |
| [Surviving evidence prototype](https://github.com/vlad-ko/synaplicity/pull/57) | A failed judgment can leave a claim unsupported. Test whether late evidence replaces one reason or adds an independent reason. |

Indexed SQL is a control. Measure the code a developer must write as well as correctness, explanation quality, latency, memory and recovery. Native execution, physical layout and adaptive organization remain open. A trillion possible states and a trillion stored observations are different experiments.

## Where the independent studies meet

The [four-domain comparison](https://github.com/vlad-ko/synaplicity/issues/58) produced a shared set of questions and one revealing disagreement about who knew an intervention had happened. [Mathematical foundations](https://github.com/vlad-ko/synaplicity/issues/62) followed with independent evaluations of those questions. The [retrospective](2027-01-01.md) explains why matching answers can still conceal different assumptions.

The [roadmap](../docs/roadmap.md) now tracks two distinct tests. Does selecting an algorithm earn its cost? Can a reviewer learn something useful about a possible connection while preserving the original evidence? Neither question settles the choice of storage format.

## Before choosing the next experiment

Work on one question at a time. Close each investigation with a short entry in its issue or findings and link it here when it changes the map.

- **Purpose.** Which decision could this change, and what mistake might still slip through?
- **Evidence.** What worked, what failed, and where can someone replay the smallest counterexample?
- **Transfer.** Try the idea in a second domain. What carried over unchanged? What did the application still have to supply?
- **Direction.** What did we learn about the shared engine? Name the next unanswered question and one line of inquiry to revisit, including what would make it worth reopening.

If an idea works in only one domain, keep the result with that case. If two domains need different operations, describe the difference before adding another abstraction. A failed benchmark can retire an implementation while the underlying question stays open.
