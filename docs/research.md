# Which conclusions still have a reason?

A briefing can turn “about 20:58” into “before nine” without adding a witness. Following the citations tells us where the estimate came from. To decide what survives without it, we also need to know which premises each conclusion requires.

This note translates two papers into tests for the [storage design](design.md). The papers solve different problems. Neither supplies a rule for deciding whether to trust an interview.

## Uncertainty and lineage

Benjelloun, Das Sarma, Halevy, Theobald and Widom, [Databases with uncertainty and lineage](https://doi.org/10.1007/s00778-007-0080-z), *The VLDB Journal* 17, 243–264 (2008). [Full text](https://www.dsc.ufcg.edu.br/~baptista/cursos/BDCopin/lineage.pdf).

An x-tuple groups mutually exclusive alternatives. A possible instance selects one alternative from each such group, subject to the lineage constraints. A group marked with a question mark also permits omission. That distinction matters. A camera frame with an unreadable timestamp can still exist in every reconstruction.

| Sections | What to borrow | Failure to test |
| --- | --- | --- |
| 2.2 and 3 | Give a candidate its own ID. Share one clock choice across the interval to which it applies. Keep the original frame separately. | A join pairs a corrected first frame with an uncorrected second frame from the same interval. |
| 3.2 and 4.1–4.2 | Use small possible instances as a reference calculation. For each allowed choice, run the same query with its source references. | A result appears in the combined view even though no admissible assignment produces it. |
| 4.3 and 6.4.3 | Check whether the premises of a result can coexist, including indirect dependencies. | Two apparently independent summaries require incompatible settings of the same clock. |
| 4.4 | Preserve the dependencies needed to interpret an extracted result. | Exporting only the agreement claim loses the interview that supplies half the comparison. |
| 5.1–5.3 | Examine what independence and mutual exclusion would mean before assigning probabilities. | A digest and a briefing increase confidence merely by repeating the interview. |
| 6.2 | Prototype an encoding in ordinary relations. Test restoration and query cost before changing engines. | Reconstruction after reload silently changes which choices are allowed together. |

**Limit.** The paper gives precise conditions for its query algorithms. A changing access policy, absence of a report, or a rule that selects the latest revision may invalidate an earlier answer when new data arrives. Recompute these views explicitly. We have no general correctness result for them.

The paper’s possible instances describe alternatives for the same data. For an intervention such as replacing a sentence, preserve the chosen history and label the continuation. A later utterance from the original exchange cannot automatically serve as a reply to the replacement.

## Assumptions and justifications

Johan de Kleer, [An assumption-based TMS](https://doi.org/10.1016/0004-3702(86)90080-9), *Artificial Intelligence* 28, 127–162 (1986). [Full text](https://www.dekleer.org/Publications/An%20Assumption-Based%20TMS.pdf).

A justification gives one way of deriving a conclusion from premises. An environment is a set of assumptions. A node’s label describes the minimal consistent environments in which the node follows from the supplied justifications. Minimal means that dropping an assumption would remove that particular reason. It says nothing about which reason is more credible.

In the [witness exercise](witness.md), W means allowing the estimate as evidence for an early exit. F means accepting the frame as an exit. C0 and C4 describe clock settings. The source documents remain on file regardless of which premises are in use.

| Conclusion | Minimal sets in this exercise |
| --- | --- |
| An adjusted minute can be computed | {F, C0} or {F, C4} |
| The adjusted minute is 20:58 | {F, C4} |
| The minutes agree | {F, C4, W} |
| There is support for an early exit | {W} or {F, C4} |

For early exit, {F, C4, W} adds nothing to the two smaller sets. For agreement, every member of that same set matters. A single flat list of citations loses this distinction.

### How to check a proposed evaluator

1. Begin with the available premises for one permitted view. Keep the provenance of each source separate from the decision to use it.
2. Within a justification, combine one supporting environment from each required input by taking their union. Collect the candidates from alternative justifications.
3. Discard sets containing a known contradiction, such as {C0, C4}. Remove duplicates and strict supersets for this conclusion only. Preserve the original proofs for audit.
4. Compare with exhaustive evaluation on small fixtures. For every consistent selection, a conclusion must follow exactly when it contains a complete supporting set. Check the empty set too. No sets means no support. One empty set means no assumptions are needed under the fixed rules.

Sections 4.2–4.7 motivate these checks. Section 4.9 suggests making a defeasible justification depend on an extra assumption. Give a replaceable calibration rule its own version and activation condition. Replay an old decision with its original rule. Avoid deleting the rule from history.

Section 4.8 matters as soon as the case grows. Ten required inputs with two disjoint ways of supporting each can yield 1,024 minimal combinations. Index reverse references first. Generate explanations on request. If a limit interrupts evaluation, return an incomplete result and never claim that the alternatives are exhausted.

## How the pieces fit

A source reference explains where a value came from. A justification explains why that value matters to a conclusion. Store both. The [PROV-O Recommendation](https://www.w3.org/TR/prov-o/) offers vocabulary for an entity, the activity that generated it and the agent responsible. An export can describe who produced a digest while an application still has to say how its estimate enters a rule.

[Driscoll and colleagues](https://www.cs.cmu.edu/~sleator/papers/Persistence.htm) describe preserving access to earlier versions of data structures. Test a shared prefix against copying a small log. Version access alone says nothing about surviving a process failure. A separate restart test must recover every committed revision.

The next comparison is deliberately modest. Implement [impact](queries.md) twice, once by recomputing the full allowed view and once using a reverse index. Reject the optimization if the answers or their explanations differ. Benchmark the number of visited records alongside elapsed time. Defer learned retrieval until it beats an explicit list on an unseen example.

## Could a better memory make the evidence worse?

The [early research log](https://github.com/vlad-ko/unspoken-geometry/issues/2) asks whether a connection that we use often should become easier to recall. Consider the briefing. Repeatedly opening it might put it first in a search. It still traces to the same interview.

Keep the justification graph fixed for this comparison. Give a retrieval method access only to records visible at the cutoff. Save its ranking separately. Test the following ideas one at a time.

| Precedent | Experiment | Control |
| --- | --- | --- |
| Chen, Petrovic and Clark, [SemMemDB](https://dsr.cise.ufl.edu/wp-content/uploads/2015/09/SemMemDB-In-Database-Knowledge-Activation.pdf) | Use ordinary relations to spread activation from the selected term through two rounds of references. Save which edges received weight. | Look up the cited sources directly. The two-round limit is our choice. |
| [HippoRAG](https://proceedings.neurips.cc/paper_files/paper/2024/hash/6ddc001d07ca4f319af96a3024f6dbd1-Abstract-Conference.html) | Seed Personalized PageRank from the same query on a hand-checked graph. This isolates the ranking step from model extraction. | Compare with direct neighbors and the same number of returned passages. |
| [Data-driven particles](https://blue-c.ethz.ch/publications/spie04.pdf) and [active memory models](https://doi.org/10.1103/PhysRevX.13.041043) | Have an application map a cue to a temporary force. Test a spatial ranking separately from the animation. | Turn off the drawing and change the layout seed. Check whether the same source is still retrieved. The physical model supplies an analogy only. |

Before testing, have a reviewer identify relevant passages on unseen fixtures. Keep those judgments out of the inputs. Compare how many of the first five results are relevant, which relevant passages were missed and how often a derivative crowds out an independent source. Test again after ten visits to the briefing. The ordering may change. The support sets, the number of distinct origins and the answer to the witness exercise must stay fixed.

A change that helps only when the picture is visible belongs in the application. If a retrieval rule helps across both a case and a conversation, expose it as an optional policy with a version. It must be possible to replay the same question with that policy disabled.
