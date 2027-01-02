# What can a downstream service conclude?

This is a design target. The JSON below illustrates the meaning of a result. Field names and the wire format remain open.

A checkout needs both payment and inventory. Each has a modeled 90% chance of being available in the same window. What is the chance that both are available?

| How failures overlap | Both available |
|---|---:|
| The two failures always coincide | 90% |
| Failures are independent | 81% |
| They never fail together | 80% |

The individual answers are identical in all three situations. If the only inputs are those two probabilities under the same conditions, the downstream service can still use a sharp bound.

```json
{
  "schema": "result-draft/1",
  "claim": "payment.available AND inventory.available",
  "verdict": "open",
  "coverage": "complete",
  "probability": {
    "kind": "bounds",
    "lower": 0.80,
    "upper": 0.90,
    "method": "frechet",
    "inputs": ["payment-17", "inventory-22"]
  },
  "scope": {
    "dataset": "shop",
    "revision": 42,
    "model": "availability-v3",
    "view": "oncall-v2",
    "window": "2027-01-01T10:00Z/2027-01-01T10:05Z"
  },
  "limits": ["dependence_unspecified"],
  "nextCheck": "Check whether both services share a failure source."
}
```

Here coverage refers to retrieval of the declared inputs. The model still permits both success and failure. The interval describes uncertainty about dependence. It does not describe sampling error. A policy requiring at least 85% cannot decide from these inputs. A 75% minimum is satisfied throughout the interval. The application owns that policy.

## What belongs in a result?

- **Conclusion.** For a possible-world query, distinguish true everywhere, false everywhere, both outcomes possible and no consistent world. An unsupported route alone cannot establish falsity. A timeout cannot establish that both outcomes remain possible.
- **Coverage and execution.** Report missing inputs and unfinished searches separately. If a conclusion survives every permitted completion, explain why it still holds. Respect visibility when exposing gaps.
- **Quantification.** Return a probability only with a stated model and basis. Distinguish enumeration, weighted inference, estimation and bounds. Name the weighting model or assumptions and give error information appropriate to estimates. A fraction of worlds alone gives a count ratio. A logically possible world can carry zero weight.
- **Replay and composition.** Pin the question, evidence revision, time, view, model and interventions. Resolve references through an authorized reader. Retain a joint expression or dependency information when available. If contexts differ, reconcile them explicitly or decline composition. A shared ID alone cannot quantify correlation.
- **Progressive detail.** A compact response must preserve qualifications that affect use. Fetch full evidence, counterexamples and challenges on demand. An omitted check may simply be unrequested. A hypothesis must remain distinguishable from recorded evidence.

## Reproduce the bound

For probabilities a and b, both cannot exceed either marginal. The union cannot exceed one, so both must be at least a + b − 1 or zero, whichever is larger. With justified independence, multiplication gives the joint probability.

Run [the example](../examples/joint.mjs) with `node examples/joint.mjs` on Node 24. It assigns 100 units of mass across both, A only, B only and neither. All 176,851 assignments produced the predicted extrema across 10,201 marginal pairs. Multiplication disagreed in 176,130 assignments. That is a property of this artificial grid, not an estimate of how often production systems get it wrong.

This tests the mathematics only. The [finite follow-up](https://github.com/vlad-ko/synaplicity/tree/ee81732ae65a4a441951ee33e92fcec79da929d1/research/composition) checked 7,680 compositions against direct evaluation and rejected nine incompatible contexts. For open questions, a pending observation may resolve the answer for **all**, **some** or **none** of its possible outcomes. Qualify this distinction by model, time and permitted view. A consumer must never infer that hidden evidence exists from an omission code. These are experimental semantics.

## What if a third service joins?

Even knowing all pairwise overlaps may leave the joint answer open. In [the three-input trial](https://github.com/vlad-ko/synaplicity/tree/5781311ea786353585504782b80b83e3fe16dd24/research/relay), each service had a 50% chance of availability and each pair had 25%. All three together could have 0% or 25%. An action requiring 12.5% would depend on which joint model applies.

If a bound already settles the decision, a consumer can use it locally. Otherwise a retained reference can let a trusted resolver evaluate the original expressions together. Recheck current access to every dependency before returning the result. A missing reference says the computation is unavailable. It says nothing about the truth of the claim. Disclose only what a consumer may keep, because revocation cannot recall past answers. These are design recommendations from a local prototype.

## What if the deciding record is 1,000 links away?

Return a concise conclusion if evidence settles the question. If more computation could help, supply a continuation. If a new observation is needed, offer a small set of paths with their dimension, what each outcome would settle, estimated cost and an authorized reference. Let callers request more detail. Preserve search limits so a client can distinguish exhausted options from an exhausted budget.

The [depth experiment](https://github.com/vlad-ko/synaplicity/tree/e6cf25fcfa98f168a56da973fd7fcabf9e5079cb/research/paths) found two useful paths to a delivery question. A device receipt would settle it either way. An easier check of server acceptance could rule it out. The first ranking wasted the second slot on a redundant pair. Keep jointly useful checks when neither alone can settle the question. The ranking and schema remain experimental.

## A suggestion changes with the budget

In [Which Friday?](https://github.com/vlad-ko/unspoken-geometry/pull/44), ask whether two saved dates match. With one check, search for the later date in either calendar. A negative result settles the question in one of four equally weighted pairs. With two checks, read the entries separately. Together they settle every pair.

For a compact result, give the first permitted check, its cost, the remaining budget and the coverage of the whole plan under stated weights. Link to the alternative branches and the evidence revision. After a check, recompute from the surviving possibilities. The coverage fraction measures how often the plan settles the question. It says nothing about which answer will win.

A caller can run out of checks while a decisive observation remains available. Keep this separate from an indeterminate question. [R8](https://github.com/vlad-ko/synaplicity/tree/67f09cbbba2f9ac1cd989a3df6036b5fbf87a349/research/next-check) assumes truthful accessible observations and small explicit worlds.

## Can the question survive without the mapping?

A buyer saved June 12 and a seller saved June 19. Under a common calendar their saved dates differ. Identifying them as one signed contract field creates a conflict. What the contract says remains unresolved.

In [R10](https://github.com/vlad-ko/synaplicity/tree/4508e10eb92a53c586ca40b6e41131750c1f0713/research/maps) a single dispute status hid useful answers. Keep the exact question, the verdict and its basis separate from translation issues. A caller can inspect a named alternative or withdraw it without erasing the records. If the comparison needs an unverified conversion or identity, withhold the cross-model verdict. A conditional answer must name its assumptions. The prototype accepts the author's choice of coordinate system and cannot check its meaning.

## What would settle it?

In [R11](https://github.com/vlad-ko/synaplicity/tree/c4476c67a8bc33c4176a8d6df86d306926b5473c/research/gaps), a plan names a fixed set of observations sufficient for every possible response under the stated model. A witness for insufficiency is a pair of situations with opposite answers and identical readings on all listed checks. A specific future reply can still be decisive. A timeout supplies no such witness.

Keep the current answer open until evidence arrives. A proposed check must stay separate from a recorded observation. Include the catalogue revision, cost basis and guarantee scope. Recheck access before returning any reference or disclosing a difference between situations.

## Who can answer?

In [R13](https://github.com/vlad-ko/synaplicity/tree/05a433f9b86f78524f5782d410d7594573504b4b/research/authority), a recommendation names an eligible provider, question, subject and revision. The proposed cost covers the fixed set. A response can shorten it. Revalidate the grant before using a late answer. A silent source removes an option for this attempt and supplies no negative evidence.

If a plan promises to survive a source outage, state the failure model. Two mirrors of one registry can disappear together. A view with no guaranteed plan may still have a useful question. Keep hidden sources out of public explanations.

## Could these sources share a mistake?

In [R14](https://github.com/vlad-ko/synaplicity/tree/0374e21f5f94ac30b4c47a7954f14e55f0042cdb/research/corroboration), under an explicit one-fault assumption, a four-to-one vote settled an answer only while the four reports were assumed to fail separately. A shared cause made both answers possible. Return the fault budget, a reference to the dependency revision and the minimum number of faults needed for each answer. A minimum is a possible explanation. It cannot identify a liar or supply a probability.

When neither answer fits the budget, flag a conflict with the assumptions. When both fit, keep the question open. Retain opposing evidence even for a decisive answer. Keep estimates learned from earlier audits separate from the logical verdict.
