# When four sources look like six relationships

Four sources make mistakes together. There are six pairs to investigate. In one experiment, all six patterns repeated in a fresh block of observations. One shared circumstance explained all six.

Synaplicity should let a reviewer explore that possibility without rewriting the evidence. A lead needs a date, a scope and a way to challenge it. The experiment below tests how to generate leads. It makes no change to stored answers, the engine, the planner or its hidden fixtures.

## What transferred

We applied one calculation to two kinds of binary observations. In a fictional warning review, an independent retrospective outcome lets us label errors. In a synthetic Unspoken Geometry study, a reader selects a line worth revisiting. The second study has no correct interpretation. A shared selection says nothing by itself about intent.

| 100 runs per setting | Warning review | Reader selections |
|---|---:|---:|
| Planted stable pairs found in both blocks | 200 / 200 | 190 / 200 |
| Other pairs retained in those runs | 0 | 0 |
| Runs with any lead when context explained everything, ignoring context | 100 / 100 | 100 / 100 |
| Same runs after accounting for context | 0 / 100 | 0 / 100 |
| Pairs retained when a second context was hidden | 600 / 600 exposed pairs | 600 / 600 exposed pairs |
| Pairs retained after revealing it, exploratory | 0 | 0 |
| Pairs retained when the partners switched, none stable | 2 | 0 |

The method passed the [predeclared screening criteria](PLAN.md). It missed ten weaker links. When partners changed, requiring recurrence also masked the new links. Preserve first sightings separately from stable candidates. No signal here establishes independence.

## Reproduce

Python 3.12.16 and NumPy 2.3.5. From this directory run

```sh
python3 study.py > runs.json
python3 report.py runs.json
python3 reveal.py
sha256sum -c runs.sha256
```

See [summary](summary.txt). Domain 0 is warning review and 1 is conversation. Each raw row holds domain, condition, seed, method and the two lists of selected pairs. We reran the generator and compared the output byte for byte. The checksum refers to the recorded environment.

For each seed we generate two blocks of 400 independent episodes, eight sources and 28 pairs. The two observed contexts have positive rates of 3% and 38% for errors, or 12% and 65% for selections. In stable runs we copy the first signal to the second in two pairs on 55% or 28% of episodes respectively. In shift runs the second block pairs different sources. Null runs have only the observed context. In hidden runs, on 25% of episodes four sources independently respond positively with probability 94% instead. These are intentionally strong, invented effects. The domains share a generator and seeds within a domain pair the controls.

Within a stratum of n episodes with a and b positives, independence conditional on the margins gives overlap k probability C(a,k) C(n−a,b−k) / C(n,b). Convolve the stratum distributions and sum the upper tail at the observed overlap. Apply Holm at 0.05 to the 28 tests per block, then intersect selected pairs. The pooled control uses one stratum. Tests enumerate all margins up to nine episodes to check the overlap calculation. Independent episodes and exchangeability inside each stratum matter. Repeated incidents, selection bias or unreliable retrospective labels can invalidate this model.

## Where the mathematics stops

Two fair binary reports agree 60% of the time when one copies the other 20% of the time and otherwise answers independently. The same four joint probabilities arise when both independently misread one fair hidden signal with error rate (1 − √0.2) / 2. The code checks all four cells. No amount of sampling those two outputs alone distinguishes these constructions under these assumptions.

This rules out a universal inference from agreement to copying. It leaves room for provenance records, independent context and explicit competing models. The exploratory [reveal](reveal.py) uses the true simulator context after scoring. The detector did not discover it. Replaying without that context restores the original candidates.

## Architectural checkpoint

The language-independent engine should preserve evidence, model versions, visibility and branch isolation. A proposed relationship should carry its input revision, permitted view, observation window, conditioning variables, method version and competing explanations. Exploring it belongs on a fork. A later explanation must leave earlier reads reproducible. Repeated retrieval can improve speed and adds no evidentiary weight. These are design proposals, not new engine behavior.

Next, independently vary whether the origin can be checked. Compare a copy, a shared upstream source and unrelated sources in similar conditions. Test whether the proposed next observation actually separates them. Transfer to telemetry by distinguishing mirrored probes from independent probes affected by the same load. In movement, a common cue could synchronize both partners. Testing an intervention there requires a transition model. This screen cannot supply one.

## Related work

- [Dong, Berti-Équille and Srivastava, Integrating Conflicting Data](https://www.norc.org/content/dam/norc-org/pdfs/Integrating%20Conflicting%20Data%20paper_PVERConf_May2011.pdf), abstract and introduction, motivate comparing shared errors. This experiment uses a different test.
- [Holm, A Simple Sequentially Rejective Multiple Test Procedure](https://www.ime.usp.br/~abe/lista/pdf4R8xPVzCnX.pdf), the sequential test, supplies the ordered rejection procedure.
- [Zhang, On the completeness of orientation rules for causal discovery](https://www.sciencedirect.com/science/article/pii/S0004370208001008), abstract, provides background on latent confounding. We do not infer edge direction.
