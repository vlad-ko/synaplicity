# Synaplicity storage charter

[All guides](README.md) · [Roadmap](roadmap.md) · [Benchmark guide](storage-benchmarks.md)

Synaplicity is a versioned storage and retrieval engine for applications that explore alternatives. A developer should be able to save a change against any retained revision, retrieve exactly what was visible there, and compare divergent histories without managing a separate copy of the dataset per possibility.

**Ridiculously fast. Intimately familiar.** Keep branch and small-write costs tied to the change wherever possible. Let callers use familiar reads and writes, explicit revision handles and inspectable data. Publish the supported query subset and errors. Performance claims require a reproducible workload and an equally correct baseline.

This page governs the product scope. The [benchmark plan](storage-benchmarks.md) defines the evidence for architecture decisions. Older proposals and demonstrations remain useful history. To change direction, update this page and record the new workload, evidence and trade-off in the same review.

## Architectural commitments

The target is an embeddable engine with a language-independent contract. Today JavaScript is the portable reference. A client should be able to supply observations, constraints, permitted views and a versioned model without rebuilding the machinery for comparing alternatives. The engine must expose where its answer depends on that model.

| Preserve across implementations | Leave open to evidence |
|---|---|
| Reproducible history, isolated forks, source identity and explicit corrections | File format, storage adapter, indexes and recovery strategy |
| The same question under the same model and visibility must retain its meaning | Runtime, language bindings, solver and choice of execution plan |
| Changes to evidence, interventions and changes to an observer’s knowledge must be distinguishable | Query syntax, how models are compiled and when to ask an external simulator |
| A hypothesis can be explored without rewriting the evidence | Link discovery, decay, caching and the proposed [review process](../research/2027-01-01.md#5-what-should-adapt) |

These are design commitments. The [implementation table](#semantics-and-implementation-status) describes the smaller working surface. The [decision history](../CHANGELOG.md) records changes of direction. Changing a benchmark winner alone does not change the contract.

## Uncertainty as a result type

A reasoning query must be able to return a machine-readable conclusion, the method and assumptions behind it, its scope and limits, and what could change it. Preserve these distinctions across services. Keep logical possibility, numerical probability, evidence coverage and computation limits separate. A caller can request more detail without changing the answer or exposing unauthorized evidence.

When combining results, preserve shared dependencies. If the inputs justify only bounds, return bounds or explain why composition is unavailable. The [result example](results.md) describes the agreed direction. The schema and implementation remain experimental.

### Progressive answers

Separate the work needed to reach a conclusion from the amount of evidence returned. Support compact answers with references for authorized expansion and continuation. Preserve the original scope and recheck current access. Show when a search is partial. If a question remains open, identify useful dimensions to investigate when the model permits it. Keep suggestions separate from evidence.

## Event store independence

An application must be able to use Synaplicity without installing a particular event store or adopting its schema, query language, ordering model or deployment topology. Keep raw events where they live. A local history must also work without an external service.

Distinguish the upstream source of evidence from the storage of Synaplicity revisions. An adapter can map source identities, event times, disclosure times, corrections and visibility into a common representation. If a source cannot reproduce a past view, retain the required authorized evidence or report that replay is unavailable. A missing partition must never silently turn into evidence of absence.

Test adapters against the same pinned model, visible evidence and question. Compare verdicts, source identities, fork isolation and historical answers after reopening. Allow indexes and pushdown when they preserve these results. Report unsupported guarantees and retrieval costs. This is a design requirement. The [working example](why.md) checks two history drivers. External evidence selection and completeness remain research questions.

## Research thesis

We are investigating whether a store organized around evolving relationships can answer questions across alternative histories cheaply enough for everyday applications. We call the broader ambition **digital neuroplasticity**. Applications can revise the relationships they record. The engine can experiment with how it stores and retrieves them. An optimization must preserve the answers for a given revision, view and set of rules.

A false alarm gives us a concrete reason to care. Several apparently separate reports can share a single error. The same storage problem appears when investigators dispute a timeline or two agents draw different conclusions from a common observation. The engine should preserve enough information to inspect each account, including the evidence that survives a correction.

| Hypothesis | Experiment | What would weaken the case |
|---|---|---|
| Sharing common history makes alternatives affordable. | Vary divergence and depth. Measure total space, writes and historical reads after reopening. | Index upkeep or slow reads consume the savings. |
| A correction can be processed in proportion to what depends on it. | Hold the affected records fixed while growing the store. Then withdraw a widely shared source. | An indexed conventional store matches the cost with simpler implementation. |
| Experience can improve retrieval. | Change the workload, retain the learned organization across restarts and compare with a good fixed order. | Learning, persisting and rebuilding the index cost more than they save. |

Measure developer effort alongside performance. An application that has to reconstruct dependencies, revisions and corrections from scratch has gained little from a faster read. Preserve counterexamples even when they send us back to a simpler design.

Use the [research map](../research/README.md) to test which operations transfer between domains. Preserve the difference between revising what we know and intervening in a modeled sequence of events. A proposal becomes part of this contract only after review.

## What a decision review must preserve

A reviewer should be able to ask which conclusions still have support after a correction and which records were available when someone acted. Those questions can have different answers. The [rollback example](start.md) shows why.

The application records source relationships and pins the revision, time cutoff, permitted view and rule versions used for the decision. A replay should preserve those boundaries. A later correction can change the current answer while leaving the earlier one reproducible. If two reports share a source, a reviewer needs the path to that source. Missing links leave independence unknown.

An index can make a frequently followed path cheaper to retrieve. Following it a thousand times adds no evidence. Test any adaptive representation against the same pinned reads before and after reorganization.

## What “infinite possibilities” means

The caller need not enumerate futures or declare a fixed number of branches. Any retained revision can acquire more descendants. A branch is a named head pointing into shared history. Space is spent on the changes actually recorded, necessary metadata and justified indexes. An application can also describe alternatives with constraints and query a bounded slice without saving every combination. Resources, retention and the cost of results are finite. A billion combinations described by one rule are not a billion stored versions.

## Implementation direction

The engine defines how a revision behaves across storage drivers. The prototype API can still change. Keep persistence interchangeable and maintain a portable implementation for browser clients. Investigate incremental execution in memory. Compare native and portable implementations on the same task before choosing a runtime. When evidence changes, reuse work that remains valid and preserve the ability to read earlier revisions. Keep SQLite as the durable reference. Continue physical storage research as a separate line of inquiry, especially where profiling isolates persistent reads, writes or recovery as a bottleneck. The [roadmap](roadmap.md#choosing-how-to-answer-a-query) records when to revisit the choice of execution methods. Require equivalent semantics, realistic workloads and recovery evidence before changing defaults. The [native research report](native.md) describes what a replacement would have to demonstrate.

## Responsibilities

| Layer | Owns |
|---|---|
| Store | Stable record and revision identity, parent links, atomic commits, snapshots, retrieval of supplied relationships and history, isolation, durable recovery and eventually efficient diffs. |
| Derived access paths | Rebuildable indexes, caches, optional dependency evaluation and symbolic representations. Every answer is scoped to a revision, permitted view and relevant rule versions. |
| Application and intelligence | Decide what to record, derive relationships, propose assumptions, judge credibility and interpret significance. The host authenticates the caller and supplies access policy. |
| Unspoken Geometry | Let people explore, inspect and reproduce a result. A visual experiment supplies a workload. Its rendering speed cannot establish storage performance. |

An optional evaluator may apply supplied rules. We are testing whether the engine can share the work of exploring alternatives, calculating uncertainty and challenging a conclusion across domains. Measure discovery, optimization and simulation separately from persistence. Keep expertise about the domain in the model. A solver timeout, missing rule, contradictory inputs and several live possibilities need different explanations.

## Semantics and implementation status

| Operation | Contract | Current implementation |
|---|---|---|
| Append | Commit one batch against an expected parent or fail without partial state. | Shared backend with volatile and SQLite drivers, plus portable history. |
| Fork | Pin any retained revision. Later edits on either path cannot alter another. | First append to a new path creates a fork. No separate empty fork operation. |
| Read | Pin the dataset, revision and visibility boundary. Retrieve the smallest useful result. | Trusted single-record lookup by revision and ID, optionally prepared across pins. Filtered readers still materialize a full path. The raw history is trusted host data. A raw view is not a permission boundary. |
| Mutate | Keep the previous revision. Record replacement, withdrawal or correction as a new change with stable identity and provenance. | Append-only source withdrawals and reversals are explicit via withdrawals(pin, asOf). Generic replacement and tombstones remain targets. Temporary source omission is a read operation. |
| Compare | Return changed records and links between two pins. Keep a temporary assumption separate from a saved branch. | Single-view evidence comparisons exist. Raw diff returns divergent commits and the common revision. Semantic comparison belongs to the host. |
| Recover | Reopen with identical heads, ancestry and answers. | SQLite replays saved commits. Targeted lazy recovery remains open. |

A commit revision records storage order. Event time records when something happened. Disclosure time records when evidence became available in the modeled view. Preserve all three distinctions. A correction received today can concern yesterday without rewriting yesterday's saved answer.

## How to check a storage change

Start with the [station investigation](walkthrough.md). Save the original as R1, then follow these steps.

1. Fork A and B from R1. In A, dispute a clock. In B, add an independent time source.
2. Advance the original path to R2 with a late correction. Reopen the store and read R1, R2, A and B in arbitrary order.
3. Check the exact source IDs, parentage and contents. Compare A with B. Discard a temporary experiment and verify that no saved path advanced.
4. Repeat with a deployment and a late incident report, keeping the storage code unchanged.

The [revision tests](../tests/revisions.test.mjs) check sibling isolation and reversal. The [backend tests](../tests/backend.test.mjs) cover publication failure and reopening. The full exercise above remains a target across domains.

## Decision rules

1. Fix the storage trace and independent expected answers before selecting an algorithm.
2. A store change must preserve earlier reads, sibling isolation and recovery. Include one adversarial shape and a cheaper alternative. Count setup and memory alongside steady-state latency.
3. Keep the portable library and SQLite as the reference until a measured storage limitation warrants another adapter. Compare the same representation across runtimes before attributing a gain to one language. Reconsider the index if lookup, validation or recovery costs erase the gain.
4. A use case earns a place in the storage suite when it introduces a distinct read, mutation or history pattern. A harder compute problem alone does not qualify.
