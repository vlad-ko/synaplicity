# What can a store reuse when the evidence changes?

A reader learns that the porch light once meant tea. Does Kit know that Mara knows the custom? The answer depends on whether Kit can see the disclosure. Store the same words and change only who observes the intervention. The answer must be allowed to change.

Codex study for #62. [Predictions](PLAN.md) preceded scoring. This uses the known #60 and #61 fixtures and a new evaluator independent of Claude's next study. No production changes.

## The calculation

1. Enumerate the bounded assignments and intervention amounts. Give each a bit position. Evaluate each recorded observation against the factual history. Use the same initial assignment for the changed trajectory and recompute affected outcomes under the replacement rules.
2. For an observer at time t, group assignments by all signals they saw through t. They know P where their whole group satisfies P. Evaluate nested questions inside out. Keep the analyst's private evidence outside this calculation. For public intervention amounts include that amount in every observer's key.
3. For one model, question, visibility policy, cutoff and intervention, store one mask per observation and an answer mask Q. Intersect the currently selected evidence masks to get V. Empty V signals a contradiction. Nonempty V entirely inside Q means must. No overlap means ruled out. Otherwise the answer is open. A missing rule gets a separate result. No probability distribution is assumed.
4. To challenge a must, look at every counterexample in the unrestricted model. Its failed evidence IDs are exactly what must be withdrawn to admit it. Choose a shortest list. Every valid withdrawal must cover at least one such list. This proves minimum cardinality for this private, fixed-model operation. Model edits and public announcements can change Q itself and require a fresh calculation.

In conversation c15 a private amount yields 2, a public amount yields 1. Reusing the answer across that change silently gives Kit the analyst's information. In movement j13 even withdrawing every observation cannot overturn the modeled necessity. It depends on the structure of the toy model. That says nothing about real opponents.

## Results

All 58 original and 12 extension labels matched. One missing-rule question was checked by name. For the remaining 69 questions, the masks matched both the row scan and #61's separate evaluator on all 353 evidence selections, including empty selections. For each must with an available counterexample, exhaustive subset checking confirmed the minimum withdrawal size. The 23 must labels include 22 with a withdrawal and one with none. See [individual answers and warm samples](stats.json). After each must, a list gives one minimum withdrawal, null means none.

Warm time ratios below divide median row scan time by median mask time. Each of nine alternating batches repeats every selection 300 times on original yes/no questions only. Both methods reuse precomputed outcomes and test the same evidence selections. The scan stops once it finds both outcomes. The timings include no model compilation, storage, explanation or minimum search.

| Conversation | Movement | Warning | Service |
|---:|---:|---:|---:|
| 4.11× | 2.08× | 1.73× | 1.23× |

The plan required at least 2× in three domains. Only two qualified. Keep this as a correctness reference. These tiny Python loops cannot establish a general advantage over SQL, a solver or compiled native code.

[Cold control](cold.jsonl). Add ten independent unused flags to service s4. The answer stays fixed. Explicit enumeration grows from 4 to 4,096 rows. Median build rises from 0.128 ms to 121.61 ms. Traced peak Python allocations during a cold indexed call rise from 19,416 to 18,313,360 bytes. At 4,096 rows the median cold scan takes 123.85 ms and the cold mask path 152.11 ms. Index construction alone takes 1.25 ms. Timings are separate samples, five each, on one shared Linux host. They do not isolate an incremental cost by subtraction.

## What to try next

Remove provably irrelevant dimensions before enumeration. Keep all inputs needed to distinguish what an observer can see. Compare projected sets, symbolic search and a strong SQL baseline using the same explanations. Include a case where a variable affects only what someone knows. Separate the cost of new evidence from the cost of a new model.

## Reproduce

From the repo root, in a checkout with both pinned commits available, use Python 3.12 without optimization. The two fetches obtain the PR histories. Use a fresh temporary directory.

```sh
git fetch origin refs/pull/60/head refs/pull/61/head
tmp=$(mktemp -d)
git archive 6e2fd00c48b6cb162f399ca0502225cee17311e0 research/common/domains | tar -x -C "$tmp"
git show a0e5c0ca1db3dc43f9e41c3ef9ccb790ea66489f:research/observer/replay.py > "$tmp/replay.py"
mkdir "$tmp/cases"
cp -r "$tmp/research/common/domains" "$tmp/cases/"
python3 "$tmp/replay.py" "$tmp/cases/domains" "$tmp/cases/extra"
PYTHONPATH="$tmp" python3 research/finite/finite.py "$tmp/cases"
python3 research/finite/cold.py "$tmp/cases"
```

The domain files supply all transitions, observers and evidence. The checker implements only this fixture language, including bounded integer and Boolean inputs. The new code evaluates named expressions on demand. It shares the fixture definitions and expected labels with earlier work. It cannot discover missing causes, validate a physical model or handle arbitrary cycles.

## Prior work

- [Van Benthem et al., Symbolic Model Checking for Dynamic Epistemic Logic](https://ir.cwi.nl/pub/24249/Symbolic-model-checking.pdf), Definition 5. The observable-variable semantics motivates our grouping by observation histories. We enumerate those groups explicitly.
- [Balke and Pearl, Probabilistic Evaluation of Counterfactual Queries](https://ics.uci.edu/~dechter/courses/ics-295cr/2021-22_Q2_Winter/reading/Probabilistic%20Evaluation%20of%20Counterfactual%20Queries.pdf), counterfactual construction. Our paired histories use shared background assignments without probabilistic inference.
- [Zaki, frequent itemset mining](https://www.cs.rpi.edu/~zaki/DMML/slides/pdf/ychap8.pdf), tidset intersection. We intersect world IDs rather than transaction IDs.
