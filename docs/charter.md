# Synaplicity storage charter

[All guides](README.md) · [Roadmap](roadmap.md) · [Benchmark guide](storage-benchmarks.md)

Synaplicity is a versioned storage and retrieval engine for applications that explore alternatives. A developer should be able to save a change against any retained revision, retrieve exactly what was visible there, and compare divergent histories without managing a separate copy of the dataset per possibility.

**Ridiculously fast. Intimately familiar.** Keep branch and small-write costs tied to the change wherever possible. Let callers use familiar reads and writes, explicit revision handles and inspectable data. Publish the supported query subset and errors. Performance claims require a reproducible workload and an equally correct baseline.

This page governs the product scope. The [benchmark plan](storage-benchmarks.md) defines the evidence for architecture decisions. Older proposals and demonstrations remain useful history. To change direction, update this page and record the new workload, evidence and trade-off in the same review.

## What a decision review must preserve

A reviewer should be able to ask which conclusions still have support after a correction and which records were available when someone acted. Those questions can have different answers. The [rollback example](start.md) shows why.

The application records source relationships and pins the revision, time cutoff, permitted view and rule versions used for the decision. A replay should preserve those boundaries. A later correction can change the current answer while leaving the earlier one reproducible. If two reports share a source, a reviewer needs the path to that source. Missing links leave independence unknown.

An index can make a frequently followed path cheaper to retrieve. Following it a thousand times adds no evidence. Test any adaptive representation against the same pinned reads before and after reorganization.

## What “infinite possibilities” means

The caller need not enumerate futures or declare a fixed number of branches. Any retained revision can acquire more descendants. A branch is a named head pointing into shared history. Space is spent on the changes actually recorded, necessary metadata and justified indexes. An application can also describe alternatives with constraints and query a bounded slice without saving every combination. Resources, retention and the cost of results are finite. A billion combinations described by one rule are not a billion stored versions.

## Implementation direction

The engine defines how a revision behaves across storage drivers. The prototype API can still change. Keep persistence interchangeable and maintain a portable implementation for browser clients. Pursue a native execution path and research a dedicated physical format independently. Require equivalent semantics, realistic workloads and recovery evidence before changing defaults. The [native research report](native.md) describes what a replacement would have to demonstrate.

## Responsibilities

| Layer | Owns |
|---|---|
| Store | Stable record and revision identity, parent links, atomic commits, snapshots, retrieval of supplied relationships and history, isolation, durable recovery and eventually efficient diffs. |
| Derived access paths | Rebuildable indexes, caches, optional dependency evaluation and symbolic representations. Every answer is scoped to a revision, permitted view and relevant rule versions. |
| Application and intelligence | Decide what to record, derive relationships, propose assumptions, judge credibility and interpret significance. The host authenticates the caller and supplies access policy. |
| Unspoken Geometry | Let people explore, inspect and reproduce a result. A visual experiment supplies a workload. Its rendering speed cannot establish storage performance. |

An optional evaluator may apply supplied rules. Automatic discovery, general mathematical optimization and simulation are separate workloads. Treat a slow application as a reason to trace the request before changing storage.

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
