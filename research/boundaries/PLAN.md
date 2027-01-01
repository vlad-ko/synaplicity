# Independent tests for #70 and #71

Freeze the following before running. Use three decimal seeds from successive eight-character hex chunks at the start of this commit ID. Python 3.12, 60 seconds per script. Preserve failures. These cases are new to the already published #70 implementation. The test author has seen its code. No claim of double blinding.

**P1.** Against #70 at ebf70326e2114a6629201f14c0232ad2b4457dcb, require exact minimal sets and predicted flips for both polarities of 2–5 parallel reporting paths, with no intermediate observation given. Also verify a width budget one below the required number finds no sets. These are synthetic one-step problems with Boolean beliefs. Label permutations repeat a topology.

**P2.** Make one intermediate reading disagree with the recorded screens, varying which one, without changing anything supplied to the engine. Expect no first check to beat uniform selection over these balanced alternatives. Score first-check hits over all variants. A win would require a check to expose more than one variant per group.

**P3.** Offer just one extra audit channel anchored to a separate observed reference. In the planted world the external disturbance also flips this audit output. Predict abstention despite a useful check in at least one group. This tests interpretation of the response. Extra failures need not belong to minimal explanations.

**A1.** Independently test the next selection question. For every state of three pairs of report and withdrawal bits (true, false, unavailable), require a local selector to match exhaustive completion. Compare treating all gaps as false and refusing all gaps. Expect both controls to fail. Test a late report, a later withdrawal and replay. This is a separate finite model, not a modification of #71.
