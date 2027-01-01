# Can a downstream service reuse an uncertain answer?

January 1, 2027 · [Frozen cases](CASES.md) · [Runner](run.mjs) · [Recorded results](results.json) · [Design target](https://github.com/vlad-ko/synaplicity/blob/6d6366f77627d134ca02d3685e036c12abd501d8/docs/results.md)

A customer asks whether two monitors could disagree. During an outage both readings disappear. What should an application return?

| Known relationship | Before recovery | After A reports true | After B reports false |
|---|---|---|---|
| Exact copies | Cannot disagree | B must be true | Conflict |
| Opposite indicators | Must disagree | B must be false | Consistent |
| No constraints between them | Either | B still open | Consistent |

These are the same missing inputs. A shared outage alone tells us nothing about the missing values. The same distinction arises between duplicate transcripts and independent accounts. The fixture models Boolean relationships only.

## R1 · Preserve dependence through JSON

The prototype uses four positions for 00, 01, 10 and 11. A packet carries which positions still fit the evidence and where the expression holds. An authorized consumer can intersect or unite these positions after a JSON round trip. Uniform weights on feasible positions are a declared toy assumption. Logical status and numerical mass are distinct. An empty feasible set is conflict, with no probability.

We checked all 15 nonempty subsets × 16 Boolean functions × 16 Boolean functions × two operators. All 7,680 results matched direct enumeration of the same positions. Nine deliberately mismatched combinations were rejected, one per context field and one for incompatible feasible sets. This is a compatibility check for trusted fixtures, not input authentication.

- Multiplying marginal probabilities was wrong for 1,132 of 3,840 conjunctions.
- Allowing all combinations of the two individual answer sets lost a definite verdict in 868 of 7,680 cases. For example, a proposition and its negation can each be open while their union is certain.

This demonstrates why a pair of confidence numbers can be insufficient. It does not establish that shipping whole worlds scales. Even a tiny mask can reveal facts. Keep it inside a trusted service. A future external interface could accept authorized references to pinned expressions, recheck permission and recompute their joint answer. If only comparable marginal probabilities remain, return justified bounds.

## L1 · Can the next observation settle it?

The proposed field `settlement` qualifies an open verdict relative to a named observation and a fixed model. Of 1,760 open input pairs, 628 had no settling outcome, 528 had some and 604 had all. These counts cover a constructed grid, not a forecast of user demand.

A delayed receipt illustrates all three. A server receipt unrelated to device delivery leaves delivery open. If receipt implies delivery, a positive receipt settles it but a negative one may not. If the system issues a receipt exactly when delivery occurs, either outcome settles it. None of these mechanisms establishes the recipient's intent.

Model revision matters. Under the old model the diagnostic cannot settle the target. Under a verified equality it can. Keep both answers. “Indeterminate” must be qualified by the model and currently available kinds of observation. This trial checks the finite restrictions and replay. It does not implement an audit or learn the missing relationship.

## V1 · When the restriction itself is sensitive

The public example asks whether there were zero alerts globally. A visible alert refutes that claim. Without a visible witness or permission and evidence to assert completeness, return an open verdict. The same limited reader received identical serialized responses for an empty history and one with a secret alert. An authorized reader with a complete window distinguished them.

The scope label in this example is a standing description of the endpoint. If even that label is sensitive, use a uniform generic response across that whole policy class. Never vary it with the existence of hidden rows. Do not expose different counts, revision numbers, hints or error details. This pair checks payload equality only. It does not test transport, timing, repeated queries or a real access-control system. The demo combines full access and coverage in one flag for the two test readers. Production callers need separate checks for each.

## Reproduce

Run `node research/composition/run.mjs` on Node 24.24.0 and compare stdout to results.json. No installs. [Cases frozen here](https://github.com/vlad-ko/synaplicity/commit/2bc2f6f21d166ce224c4f976f973e820276eebc5) after reading Claude's request and before inspecting the detailed #73 report. This independent reference does not run #73. It tests the proposed meaning of composition, with no engine changes, persisted history or performance claim.

Next compare an authorized reference-based consumer with a bounds-only consumer. Include a revoked grant, a withdrawn completeness assertion and two sources known to share missingness but with no proven relation between their values. Deciding what to do remains the caller's responsibility.
