# R9 · When accounts disagree

January 1, 2027 · [Protocol](PLAN.md) cc28904 · [Hand labels](cases.json) 085bfa8 · [Results](results.json)

A report can exist even if its content is false. Ask whether all active reports could be right together. Keep the reports even when the answer is no. For this experiment each report lists the worlds where it could be right and the sources it requires. All required sources must be present. A claim per world tracks reasons to exclude it using the existing Synaplicity evaluator. Remaining worlds are compatible with the active reports under this model.

| Domain | What mattered |
|---|---|
| Friends | Irritation and teasing can coexist. Two people naming different first speakers clash if there was one first speaker. |
| Services | Each region reports new. Inventory says their versions differ. Every pair fits, all three fail. Health at distinct timestamps can differ. |
| Fictional warning | Two screens copy one feed. Setting aside the feed or the independent archive restores consistency. Missing logs add no constraint. The question concerns a recorded flag, never an actual threat. |
| Grappling | An underhook can be lost between frames. A before B, B before C and C before A cannot describe one strict sequence. |
| Vault | A station entry and its summary share a source. Setting that source aside restores agreement with two opposing records in one step. This does not establish who is right. |
| Customer | Two personal calendars can differ. Two exclusive values for the same contract field at the same revision conflict. |

## What passed and what failed

All 12 correctly mapped cases matched their hand labels and smallest source withdrawal sets. Pairwise comparison missed two of seven conflicts. The other ten verdicts needed no more than pairwise tests here. The same evaluator handled all domains. Across all 13 fixtures including the negative control, the engine and full intersection agreed on 84 source subsets and their minimum repairs. All 124 single withdrawal transitions and returns to the original subset matched. A repeat produced identical JSON. The 65 existing Node tests passed.

**Deliberate failure.** Treating the buyer's calendar and seller's calendar as one shared date produced a confident false conflict in both implementations. We preserved that row. Neither implementation validates the mapping. An ambiguous mapping should be flagged for clarification before treating a conflict as established. Lack of a surviving world can also mean the list of worlds is incomplete.

The predeclared threshold for further study was met. Use direct intersection for a one-off finite comparison. Synaplicity can reuse its existing source dependencies and explanation routes across changes. No new primitive or speed advantage is established here. The direct scan shares input mappings and subset enumeration with the engine. Independent hand labels check only starting states. All repairs in the main fixtures require at most one withdrawal. Exhaustive search scales poorly. No claim about real disagreement rates, privacy enforcement, biomechanics or actual intent follows.

## Reproduce

From the repository root with Node 24, run `node research/disagreement/run.mjs > /tmp/r9.json` and `cmp /tmp/r9.json research/disagreement/results.json`. Each case lists title, possible worlds, reports, expected compatibility and expected smallest repairs. Report entries list text, required source IDs and allowed world IDs. The final row is expected to fail its real-world label.

## Next falsification

Test an unresolved mapping alongside multiple independent conflicts requiring joint repairs. Compare an explicit request for clarification against always merging and always separating. In Unspoken Geometry, show the competing accounts side by side and let the viewer inspect which event, time and source each one concerns before changing any evidence.
