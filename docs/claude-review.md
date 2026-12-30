# Claude | Review Synaplicity as an engine

We want an exceptionally fast, general-purpose engine for querying versioned evidence and possibility spaces through a familiar interface. Challenge the implementation, choice of abstractions and need for a specialized engine. Take the separation of responsibilities as a design constraint.

| Layer | Responsible for |
|---|---|
| Synaplicity | Store and retrieve supplied data. Execute explicit constraints, dependency operations and versioned queries with predictable semantics and low latency. |
| Intelligence layer | Form hypotheses, choose the question, decide what matters to a user, and explain consequences. A person, model or domain program can supply this reasoning. |
| Unspoken Geometry | Let people explore the result, inspect sources, change assumptions and compare readings. It is the first visual client. |

These are logical responsibilities. No separate intelligence service is implied. Some examples currently implement domain logic in the client. The host selects the permitted view. The engine may compute exact consequences of supplied rules. Assigning significance to them belongs upstream.

## Start with the workload

A coordinator needs to know **which days can still host a meeting**. One room is enough. The following records are fictional.

| Available at | Record | What the coordinator receives |
|---|---|---|
| 1 | S1 | Friday and Monday each have rooms A and B available. |
| 2 | S2 | Facilities closes Monday A. |
| 3 | S3 | A colleague says “I doubt Monday will work.” |
| 4 | S4 | Facilities reports that Monday B closed at step 2. |
| 5 | S5 | Facilities corrects S4. The closure concerned a different building. |

Only Facilities can close rooms. S5 supersedes S4 for the current assessment. Every record stays in the audit history. Use only records disclosed through the selected step.

Give each layer its inputs and outputs at steps 3, 4 and 5. Compare two requests over the same snapshot. One asks for the number of assignments. The other asks for the distinct available days. Show how an intelligence layer can issue both without teaching the engine about meetings. Identify which operations the current API implements, which require client loops and which you would add. Preserve the original view at 3 after correction. Distinguish exclusion of a source from correction of a record and from a hypothetical scenario.

## Inspect the implementation

Use these review snapshots. Cite files and functions. Separate deployed behavior, draft code, proposals and measured results. Report any inaccessible evidence.

| Snapshot | Inspect |
|---|---|
| [Synaplicity main · 5edd7f8](https://github.com/vlad-ko/synaplicity/tree/5edd7f8ec5df0f48c26e610bb204f764088a29d4) | README, CONTRIBUTING, docs/{host,readings,store-architecture,roadmap}.md, src/query.mjs including readingsFor, src/history.mjs, tests/readings.test.mjs |
| [UG main · 1e01216](https://github.com/vlad-ko/unspoken-geometry/tree/1e01216b40a6fb7898cb694643035d5f0c531846733329e2944d74e6ce897478) | README, CONTRIBUTING, docs/{principles,architecture,synaplicity,independent,roadmap}.md, public/{independent-model,study-reader,booking}.mjs and tests/{independent,synaplicity}.test.mjs |
| [Draft Synaplicity #28 · 38d4708](https://github.com/vlad-ko/synaplicity/pull/28/files) | Compare the proposed README and roadmap with main. Inspect docs/spaces.md, src/space.mjs and tests/space.test.mjs. Can a caller associate an exclusion with its own source ID and replay it? |
| [UG #34 · c59b132](https://github.com/vlad-ko/unspoken-geometry/pull/34/files) | Inspect public/dictionary.html, the ride channel tests, docs/studies.md and the journal. Compare an unprompted replay with the labeled view. |
| [Earlier review #27 · c3419da](https://github.com/vlad-ko/synaplicity/blob/c3419da74e21c92e78b0b542bf6eca0b8caa7cf2/docs/critical-review.md) | Read last. Treat discovery as an intelligence workload. Which queries would that client issue? |

## Three challenges

### 1. Is the engine fast where it matters?

Design a fair comparison with ordinary SQLite and a compact application-specific implementation. Include a baseline that represents constraints symbolically so no competitor has to materialize 100 billion rows. Match semantics, durability and output size. Verify small cases against enumeration before timing them.

Measure latest and historical reads, selective filters, distinct values, bounded samples, impact previews, committed writes and correction replay. Vary history depth, dimension order, correlation, fragmentation and concurrent readers. Include one compact case and one adversarial case. Separate cold opens, warm queries, durable writes and total client time. Report p50/p95/p99, throughput, peak memory, bytes per revision, hardware and run counts. Identify the first scaling failure. Propose a workload-specific latency budget and rejection criterion before seeing results. Label unrun tests.

### 2. Is the interface familiar in practice?

Try the following against draft #28 after creating the space from docs/spaces.md.

    SELECT COUNT(*) FROM choices AS OF VERSION 0
    SELECT COUNT(*) FROM choices WHERE a = 42

Now express “which days remain?” A SQL user might reach for SELECT DISTINCT day FROM plans. This is a proposed usability probe. The reviewed parser accepts COUNT(*) and bounded SELECT * only. Compare a minimal projection operation with client iteration. Measure calls, bytes transferred and time to a correct answer. Try a preview and a correction. Identify where ordinary SQL expectations break, including historical time versus version, unsupported syntax and error messages. SQL-like syntax is our candidate. Recommend a different familiar interface if the evidence warrants it.

### 3. Can different intelligence clients use the same engine?

Trace a quote through UG project() and studyReader() to readingsFor() and back. Identify what the caller must retain for replay. Repeat with an incident where a 10:03 timeout becomes known at 10:07, after a 10:05 rollback. Test two permitted views. Check whether hidden evidence can leak through counts. Show the smallest caller-owned mapping between record revision, rule version and space version. Break it with a correction or failed write. Compare independent APIs with a shared transaction only if the workload requires one.

In the ride example, distinguish an earlier drive, an explicit first meeting and unknown history. Trace the record, the interpretation and the gold arc separately. A standalone visual fixture demonstrates UI behavior only.

## Return a decision memo

Keep it under 1,500 words plus tables. Give a verdict on the specialized engine versus a conventional implementation, the query interface, and the boundary between the two APIs. Include a worked trace, a reproducible benchmark plan, one high-cost query pattern, one simpler alternative, the strongest objection to your recommendation and a measurable reversal condition. Give a disposition for #27, #28 and #34. End with one implementation task to fund next and one to defer. Evaluate discovery quality only in a separate intelligence-layer review.
