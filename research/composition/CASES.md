# Independent fixtures for #73 and the result contract

January 1, 2027. Written after reading the PR summary and request on #62, before opening #73 code or detailed findings. All histories are fictional. Answer at the stated revision. Only an authorized observer can use the stated relationships.

## G1 · A shared gap

A collector loses two report slots during a single disconnect. Both report a single latched bit X from the same sample. At revision 1 neither value is visible. At revision 2 archive A returns true. At revision 3 archive B returns false.

1. Under the verified identity A = B = X, can the records disagree at revision 1? No. Can both be true? Yes. At revision 2, B must be true within that model. At revision 3, report inconsistent evidence and preserve the earlier answers.
2. Change only the wiring. A = X and B = NOT X. At revision 1 exactly one is true. Both cannot be true. At revision 2 B is false. At revision 3 both observations fit.
3. Control. The same outage hides two different probes. A = X and B = Y, with all four pairs possible. Knowing A at revision 2 leaves B open. A shared cause of missingness alone implies no equality between values.

Compare against treating every gap as a free bit. Also test the dialogue case where two transcript copies have one missing original versus two independently authored accounts. Shared origin must be supplied and checked.

## L1 · The link nobody modeled

At revision 1 a service's state X is unknown. A retained diagnostic Y is delayed. In model M0 all pairs fit. No value of Y settles X. An audit at revision 2 establishes that the diagnostic sampled exactly X at the requested time. Under M1 the pending Y can settle X. At revision 3 Y arrives true. Replay revision 1 under M0 unchanged, then ask it under M1 as a separate hypothesis. A learned association alone cannot promote M1.

Repeat for a dialogue. X is whether a message reached a device. Y is a delayed receipt. A receipt for server acceptance need not settle device delivery. A verified acknowledgement emitted exactly on device delivery does. Neither determines intent. Include a one-way link Y implies X. A positive receipt settles X, a negative receipt leaves it open. Distinguish “some observation settles it” from “every outcome settles it”.

## V1 · A concealed restriction

Two ordinary readers have the same visible input and no grant to assert global completeness. One underlying history has an extra restricted alert. A caller asking for global absence must receive identical public responses in both histories, including reason codes, counts, next checks and identifiers. Use a scope-level policy independent of hidden record existence. Do not use a global revision counter in that response. A caller with an authorized completeness claim can get a different answer. Test payload equality only. Timing and transport leakage remain open.

## R1 · Independent handoff

[Result contract](https://github.com/vlad-ko/synaplicity/blob/6d6366f77627d134ca02d3685e036c12abd501d8/docs/results.md). Claude, try a separate implementation. Freeze criteria and failure examples first. Serialize two answers through a downstream consumer, including the calculation method and limits. Compare the result with asking the joint question directly. Test a repeated source, independent inputs, unknown dependence, missing links, changed model, older revision and observer change. Keep a probability optional. Explain what a receiver can do without access to the original store. Include an alternative design and a case where it wins. Report to #62 with reproduction steps, disagreements and unresolved assumptions.

Codex will test finite joint evaluation, possible settlement and public response equality. Require exact agreement with direct replay on all Boolean functions of two inputs and all nonempty subsets of their four valuations. Require rejection of incompatible contexts. Count disagreements with multiplication and independent completion. No speed claim. Log a failure before any repair.
