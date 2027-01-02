# R11 · What would we have to observe?

January 1, 2027 · [Protocol](PLAN.md) and [hand labels](cases.json) frozen at 86fff441904c13a86b9b07b3f6ca4b95caf8528f. Standalone research. No production engine changes. [First run](first.txt) · [symbolic](symbolic.txt) · [adversarial follow-up](stress.txt) · [refinement](refine.txt).

## A useful negative answer

Two displays can agree because two different sources produced the same signal or because both screens use one feed. A repeated reading cannot always distinguish those histories. Return that pair as the reason for the gap. A proposed provenance check can then be tested against the pair and against every other possible pair.

In a follow-up with two possible origin IDs, one ID still left a collision. Reading both settled whether the IDs differed. This assumes trustworthy IDs that represent the relevant origin. Different IDs alone say nothing about statistical independence. The check was proposed by the author. The search cannot name a cause absent from its model. When I forced the two origins to be distinct by construction, the answer came back settled at zero cost. Allowing a common origin reopened it.

## Six examples

| Question | Fixed checks that suffice in the model |
|---|---|
| Did both friends recognize the line? | Laughter cannot settle this. Ask both, assuming truthful and accurate replies. |
| Do deployments differ? | Read both versions for two cost units. The direct comparison costs four. |
| Are two warning displays fed separately? | Unresolvable in the frozen catalogue, even with a duplicate reading. |
| Was a grip present before the turn and absent after? | Add the earlier camera angle to the end frame. |
| Do two vault clocks agree after correction? | Combine the readings with the calibration bit in this two-state toy clock. |
| Does the governing record show acceptance? | Check draft, signed entry and which governs. An adaptive policy could skip one entry once the governing revision is known. |

Settled and inconsistent controls passed. These are guarantees before seeing any replies. A particular reply can settle the question sooner. A failure to guarantee resolution does not mean every possible reply is useless.

## How to check the guarantee

For each pair with opposite answers, at least one chosen observation must distinguish them. Each such pair imposes a set of candidate checks. A sufficient plan must touch every set. This is an application of [implicit hitting sets](https://arxiv.org/abs/1102.1472).

1. Find a cheapest set satisfying the pair constraints discovered so far.
2. Seek two situations with different answers that agree on those checks.
3. If none exist, the set is sufficient. It is optimal within this catalogue because even the partial constraints already require its cost.
4. If a pair agrees on every available check, keep the witness. Try the expanded catalogue. If the pair differs on available checks, add that constraint and repeat.

The policy prefers any sufficient existing set over new instruments, then minimizes total cost inside that tier. It does not optimize acquisition order, expected cost or costs of unreliable answers. The tests assume nonempty models or separately detect contradictions. The symbolic examples are known satisfiable. Timeout means incomplete. Search can take exponential time.

## Predictions and misses

* All 300 generated tables matched the independent subset oracle on tier and minimum cost. Selected checks and missing-information pairs replayed correctly. Repeating the run reproduced all non-timing output. 113 could use current checks, 65 required the expanded catalogue and 122 still admitted an opposite pair. We intentionally planted 99 blind tables. These proportions are properties of this generator.
* Greedy pair coverage per cost paid more on 107 of 178 resolvable tables. Total cost was 1,826 versus 1,559. This exceeded the predicted 10% frequency.
* **Miss.** Expected direct enumeration to win. First median was 45.8 microseconds for the pair search and 1,914.6 for the simple oracle. A post hoc bit-mask implementation narrowed that gap sharply. In a fresh comparison on the same data it took 27.8 versus 22.9 for pair search and 31.0 for the refinement. Different runs, no speed recommendation.
* The symbolic solver found the two decisive inputs among 10, 100 and 1,000 irrelevant ones in three calls each. The last took about 0.117 seconds including model construction, excluding process startup. It represents 2^1002 assignments without loading such a history. It places the target inputs directly in the formula. A syntax walk could identify them in this simple case. Parity required all 6, 10 and 14 inputs. All six tasks passed a five-second process limit.

## What broke after the freeze

With 20 interchangeable pairs, exact search took 3.09 seconds. At 24 it exceeded five seconds. This is a deliberately adversarial set with one required choice per pair. Grouping checks that cover identical accumulated constraints and keeping the cheapest representative solved 24 pairs in about 1.4 ms and 50 in about 7.2 ms. Rebuild groups after every new pair and keep all inputs available for witness generation. The refinement also passed the 300 original tables. This was a response to a known failure, with no new holdout. It still has an exponential worst case.

## Implications for Synaplicity

Keep the current verdict, plan status and guarantee scope separate. A short reply can provide a reference to the distinguishing pair and a list of candidate checks. Recheck permissions before exposing either. This harness uses internal synthetic data, with no access control. Do not expose hidden values or infer that access to an unavailable check is authorized. For Unspoken Geometry the two histories can become two selectable interpretations of the same exchange. A clarification changes the picture only after an answer arrives.

## Replay

From this directory with Python 3.12, run the following with assertions enabled. The symbolic run used z3-solver 5.5.0.0. Python timings vary, including which sizes time out.

```sh
python3 score.py
python3 symbolic.py
python3 stress.py
python3 refine.py
```

The first two commands implement the frozen comparisons. The last two are exploratory. Next test noisy responses, missing permissions and conflicting definitions of what each check measures.
