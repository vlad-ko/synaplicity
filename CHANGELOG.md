# Synaplicity decision history

We want someone revisiting a decision to see what was known at the time. We owe our own decisions the same treatment.

This log records changes in direction, including corrections. It is not a release list. The [charter](docs/charter.md) defines the current contract. The [research map](research/README.md) keeps the problems in view. The [roadmap](docs/roadmap.md) says what to test next.

## 2027-01-02 · Preserve the assumptions behind corroboration

In [R14](https://github.com/vlad-ko/synaplicity/tree/0374e21f5f94ac30b4c47a7954f14e55f0042cdb/research/corroboration), four reports could share one fault. Modeling that link reopened a mistaken verdict with all five reports unchanged. Keep authority, observed accuracy and fault assumptions separate. Historical weights helped in stable conditions and failed after a shift. Test using history to prioritize checks before considering stronger uses.

## 2027-01-02 · Keep permission and source availability separate

In [R13](https://github.com/vlad-ko/synaplicity/tree/05a433f9b86f78524f5782d410d7594573504b4b/research/authority), a copied report could come from several providers and still disappear in one outage. Test recommendations against shared origins. A grant covers a specific claim, subject and revision. It cannot guarantee a truthful reply. The fixed plan sometimes asked the wrong question first. Adaptive ordering helped most under simulated outages. Keep it experimental.

## 2027-01-01 · Explain why more of the same evidence may fail

In [R11](https://github.com/vlad-ko/synaplicity/tree/c4476c67a8bc33c4176a8d6df86d306926b5473c/research/gaps), two opposite answers could survive even after every listed check. Preserve a pair as a reason to seek a different measurement. Distinguish a fixed guarantee from a useful next check, an incomplete search and a new observation suggested by a person. Keep this experimental until permissions, reliability and changing definitions are tested.

## 2027-01-01 · Preserve the scope of an answer when a mapping fails

In [R10](https://github.com/vlad-ko/synaplicity/tree/4508e10eb92a53c586ca40b6e41131750c1f0713/research/maps), two calendar dates differed even while the proposal to treat them as a single field failed. Preserve an answer about the original entries alongside a separate translation issue. Never substitute it for the contractual commitment. This is an experimental design direction. We still need a test for queries whose very meaning depends on a translation.

## 2027-01-01 · Ask how many checks the caller can afford

Keep budget-aware suggestions experimental. In [Which Friday?](https://github.com/vlad-ko/unspoken-geometry/pull/44), the best first question changes with the budget. A single calendar entry settles nothing, yet two entries always settle the dates. A fixed pair works as well as an adaptive policy there.

In [R8](https://github.com/vlad-ko/synaplicity/tree/67f09cbbba2f9ac1cd989a3df6036b5fbf87a349/research/next-check), letting the second check depend on earlier answers gained 13.77 percentage points over the best fixed subset on small synthetic tables. The gain justifies further testing. It does not establish an enterprise latency target or a probability about real people. Keep the reasoning separate from the presentation.

## 2027-01-01 · Let the caller choose how far to explore

**Decision.** Support progressive results and scoped references. Distinguish a settled answer, more search and a suggestion to collect new evidence. [The prototype](https://github.com/vlad-ko/synaplicity/tree/e6cf25fcfa98f168a56da973fd7fcabf9e5079cb/research/paths) tests depth and preserves a ranking failure. The public interface remains open.

## 2027-01-01 · What must cross a service boundary?

**Research.** [#75](https://github.com/vlad-ko/synaplicity/pull/75) tested exact downstream evaluation against self-contained summaries. Pairwise information can miss a three-way dependency. References reduced repeat transmission on larger fixtures and added setup and access costs. Preserve the option to use bounds offline. The experiment establishes no default transport.

## 2027-01-01 · When does waiting help?

**Research.** [#73](https://github.com/vlad-ko/synaplicity/blob/7a03dad05e57062684094e7b968d6249f4e753fd/research/uncertainty/README.md) distinguishes questions that retained records could settle from those requiring a new observation. [#74](https://github.com/vlad-ko/synaplicity/tree/ee81732ae65a4a441951ee33e92fcec79da929d1/research/composition) separates cases where only some outcomes would settle the question. One outage can hide independent readings. Preserve relationships between values separately from how they went missing. Keep disclosures within the caller’s permitted view.

## 2027-01-01 · Carry uncertainty into the next query

**Decision.** Treat uncertainty as a [first-class result](docs/results.md). Preserve method, scope, limits and dependencies through composition. Two 90% inputs can imply a joint probability anywhere from 80% to 90%. The decision covers the semantics. No wire format or new engine API has shipped.

## 2027-01-01 · What silence can establish

**Research recommendation.** [Independent tests](https://github.com/vlad-ko/synaplicity/tree/abf93b2f8b403659b4d112de453b52acacec7e47/research/boundaries) support a public Challenge request with explicit bounds. Whether it needs a new mathematical primitive remains open. Finding no useful check among minimal explanations leaves larger failures possible. Report retrieval coverage separately from logical uncertainty. A complete absence of recorded alerts still leaves the actual health of a service open without a model of detection.

## 2027-01-01 · A correct answer to the wrong revision

**Research.** [#69](https://github.com/vlad-ko/synaplicity/pull/69) found that a small application beat both general implementations on the tested histories. Reusing prepared comparisons reduced the engine's cost. All three paths could silently return stale support if the host lost the content of a withdrawal. Record IDs alone cannot establish that a revision survived intact. Test coverage and content separately at the adapter boundary. No engine default changed.

## 2027-01-01 · Keep the event store interchangeable

**Decision.** [Event store independence](docs/charter.md#event-store-independence) applies to the upstream evidence source as well as the choice of history driver. Preserving a past answer may require retaining evidence outside the upstream store. That has a storage and access-control cost.

**Demonstration.** [Could I build this with AI?](docs/why.md) shows where a direct function suffices and what replay adds. Developer effort remains unmeasured.

## 2027-01-01 · When two corrections interact

**Research.** [#67](https://github.com/vlad-ko/synaplicity/pull/67) counted billions of combinations for disjoint corrections. Adding separate effects failed on just two overlapping choices. The [experiment register](research/EXPERIMENTS.md) preserves the failed assumption and the narrower repair. The raw test processed 1.168 billion readings. The trillion-scale trial generated summaries only.

## 2027-01-01 · The planner passed. Should we use it?

**Research update.** [#66](https://github.com/vlad-ko/synaplicity/pull/66) saved 25 ms across 80 small questions. The broader comparison tied on total time, though the planner stayed close to the fastest method more often. [The recorded run](research/2027-01-01.md#the-blind-planner-test) explains why both observations matter.

**Recommendation pending review.** Pause planner tuning for Boolean questions. Keep a strong solver and small exhaustive examples as controls. Investigate which missing assumptions could overturn a conclusion and what observation could distinguish the alternatives. No engine default changed.

## 2027-01-01 · What can the engine reuse?

**Decision.** Pursue an embeddable engine with a language-independent contract. Keep JavaScript as the portable reference and SQLite as the durable comparison. The implementation language, solver, planner and disk format remain open. We want applications to describe a problem once and let the engine do the reusable work of exploring alternatives.

**Correction.** A stronger solver reversed a headline speed comparison on all six rerun streams. Stop using the old 8–45× advantage to justify an execution strategy. The [retrospective](research/2027-01-01.md) records both comparisons, their limits and what remains promising for counts and costs.

**Research.** Two studies found relationships between sources that shared errors. Both could be fooled by missing context. Explore those links separately from established evidence. The promotion policy is still open. The planner and the learned-link studies are separate experiments.

[Full retrospective and open decisions](research/2027-01-01.md) · [Mathematical foundations](https://github.com/vlad-ko/synaplicity/issues/62)

## 2026-12-31 · What did the reviewer know?

**Decision.** Preserve the exact revision at the decision boundary. Three of six modeled decisions accidentally included their own outcomes when we used timestamps alone. The corrected replay changed those judgments from established to possible. Public incident reconstructions can stay under research with sources, assumptions and estimated disclosure times labeled. Routine examples remain fictional.

**Open source.** The repository carries [Apache-2.0](LICENSE), the project [NOTICE](NOTICE), [third-party notices](THIRD_PARTY_NOTICES.md) and [citation metadata](CITATION.cff). Preserve attribution when sharing code and cite the tested revision when publishing results.

**Engineering.** Prioritize incremental evaluation and separate it from storage, retrieval and output costs. The deep-fork test exposed expensive ancestry walks. A different SQLite layout handled that workload. A custom file format remains a question to test when a concrete workload warrants it.

[Replay correction](research/possibility/FINDINGS.md) · [Historical handoff](research/HANDOFF.md) · [Maintainer decisions](https://github.com/vlad-ko/synaplicity/pull/51)

## 2026-12-26 to 2026-12-30 · From dialogue to a store

Two people can read “Okay” differently. A later disclosure can change a reading without changing the original words. We separated the visual experiment from the store so another application could preserve its own observations, interpretations and alternative histories. The station clock gave developers a small case they could inspect.

[Unspoken Geometry journal](https://github.com/vlad-ko/unspoken-geometry/blob/main/docs/journal.md) · [Competing readings](docs/readings.md) · [First architecture review](docs/independent-review.md)

## Adding an entry

Use the [retrospective checklist](CONTRIBUTING.md#recording-a-research-decision). Add an entry when a result changes a recommendation, a decision changes scope or a correction changes how a reader should interpret earlier work. Keep the original evidence and link the correction in both directions.
