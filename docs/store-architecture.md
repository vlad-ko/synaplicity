# Synaplicity store architecture

**Open for review · 27 December 2026**

 Should the first shared store run on ordinary PostgreSQL? What would justify moving part of Synaplicity into an extension?

A timeout occurred at 09:54. The on-call engineer saw it at 10:04. We imported the incident report on Friday. Which of those times belongs in the database?

All three. Now try reconstructing the decision the engineer made at 10:03.

## Working proposal

Start with a portable library and a PostgreSQL adapter for shared histories. Keep SQLite as a local reference. Borrow the idea behind [TimescaleDB](https://github.com/timescale/timescaledb). A developer should be able to add a specialized capability to a database they already operate. Whether we need to run code inside PostgreSQL is a separate decision.

The useful operation is to reopen a decision, change one premise and show exactly which reasons survive. A different application should be able to do that without importing a single line from Unspoken Geometry.

## Where we are

| Revision | What a reviewer can run |
| --- | --- |
| [Main at `ad812db`](https://github.com/vlad-ko/synaplicity/tree/ad812dbb89c545054bdbb2c48c747a9b4daeaace) | The [reader](../src/query.mjs) accepts SQL-like text and structured JSON. `REVIEW` traces a claim. `IMPACT` temporarily withholds one record. The host supplies a permitted snapshot and rule implementations. |
| [Draft PR #6](https://github.com/vlad-ko/synaplicity/pull/6) at [`4cf094c`](https://github.com/vlad-ko/synaplicity/tree/4cf094c910e95df3f627237751a660b12b8bdfd7) | The [history prototype](https://github.com/vlad-ko/synaplicity/blob/4cf094c910e95df3f627237751a660b12b8bdfd7/docs/history.md) stores ordered batches with one parent each. SQLite persists them as JSON. A fork pins an exact revision. Loading rebuilds indexes in memory. Reading materializes one path. |

There is no PostgreSQL adapter yet. The reader cannot substitute a value or enforce mutually exclusive choices. Two defects matter before using it as a benchmark. It can ignore unknown evidence fields, and `difference()` can label a transition from `needs-review` to `unsupported` as unchanged. Check full states against an independently written answer key.

## Proposed division of work

| Owner | Responsibility |
| --- | --- |
| Storage adapter | Atomically append a batch, check its expected parent, retrieve an authorized revision and traverse stored references in either direction. |
| Synaplicity library | Define branch visibility and how a conclusion depends on its premises. Explain what changed. Keep the same query semantics across backends. |
| Host application | Identify the audience, supply versioned rules and decide what a record means. A negotiation supplies scheduling rules. An incident review supplies a time window. |

Keep the structured query interface available to agents. A model may propose a link with a source location and model version. Store its review status separately. Only accepted links participate in ordinary results. A summary that cites an interview introduces no additional witness. Treat source text as data, even when it contains instructions.

## Sketch to challenge

Start with ordinary relations. Scope all keys to one history. Keep the original source payload alongside the indexed facts.

- **Revisions and branch heads.** A revision names its parent. A branch points to its current revision. In one transaction write the batch and advance the head only if it still equals the expected parent. A stale writer must leave no rows behind. A fork can point to an older revision.
- **Records.** Give each stored occurrence a stable ID and an ordinal within its revision. Two branches can both call a record `t2` and give it different words. References must resolve within the selected ancestry. Preserve event time, disclosure to the relevant audience and database ingestion separately. Corrections append a link to the earlier record.
- **Justifications.** Give each reason a group ID. Every required premise in a group must hold. A separate group can supply another reason. Index both directions. Keep rule IDs and versions with the group. Pin the rule implementation for replay or flag it as unavailable.
- **Reads.** Resolve authorization and ancestry before following citations. Apply the disclosure cutoff. A later parent write stays outside the fork even with the same timestamp. Withholding a permitted premise temporarily leaves its citation visible. A restricted record must also suppress wording that would disclose it.

A simpler alternative deserves a test. Keep the draft’s immutable JSON batches and rebuild a relational index from them. Which operation would force us to make individual rows authoritative?

## One test every candidate must pass

Use the [incident exercise](design.md#what-to-implement-first). A queue signal occurs and becomes known at 09:52. A timeout occurs at 09:54 and becomes known at 10:04. The release is at 10:00. Import both observations later. The fictional rule `two-signals-v1` requires both distinct pre-release signals within an inclusive window ending at the decision. Count by occurrence time after filtering by disclosure.

| Decision | Window | Eligible evidence | Rule satisfied? |
| --- | ---: | --- | --- |
| 10:03 | 20 min | Queue only | No |
| 10:05 | 12 min | Timeout only | No |
| 10:05 | 13 min | Queue and timeout | Yes |
| 10:05 | 13 min, timeout set aside | Queue only | No |

The queue observation stays on file even when the shorter window excludes it. The rule cannot establish what caused the incident.

Repeat after a restart. Append a correction at 10:07 that moves the queue signal to 09:51. A separate retrospective calculation using that correction should fail the 13-minute test at 10:05. The original 10:05 view must still pass. Then try the [camera case](witness.md). A single frame cannot use both zero and four minutes of offset in one explanation. A digest and briefing copied from one witness still trace to one source. Test this after export and restore. [Benjelloun et al., §4.4](https://doi.org/10.1007/s00778-007-0080-z) motivates retaining the dependencies needed to interpret an extract. See the [research notes](research.md) for the failure cases.

## What would change the choice?

| Candidate | Question worth measuring |
| --- | --- |
| SQLite | What does the existing local implementation cost to reopen and replay? |
| [PostgreSQL](https://www.postgresql.org/docs/current/queries-with.html) | Can indexed relations and recursive queries retrieve just the relevant ancestry and evidence? |
| [PostgreSQL with ProvSQL](https://provsql.org/docs/user/introduction.html) | Which application justifications can query provenance reproduce? Where must the host still declare them? |
| [XTDB](https://docs.xtdb.com/about/time-in-xtdb.html) | How much custom logic remains when disclosure differs from ingestion and branches share history? |
| [Neo4j](https://neo4j.com/docs/cypher-manual/current/patterns/reference/variable-length-paths/) | Does faster traversal, if measured, offset the cost of enforcing branch visibility and replay? |

Start with SQLite and plain PostgreSQL. Require identical permitted results and source IDs. Test competing writers, same-time forks and restricted inputs. For passing designs, report cold reopen time, p95 review and impact latency, bytes added per fork and restore effort. Record dataset size, branch depth, hardware and versions. Try a specialist backend only against a specific weakness. Consider a native extension if profiling locates a bottleneck that ordinary SQL and indexes cannot reasonably address.

## First review

Please propose the smallest schema that passes the incident test. Walk one write and one historical read through it. Give a counterexample that breaks the proposed design and identify the cheapest test that would settle the dispute.

Use the draft PR for discussion. Cite the revision reviewed. Distinguish a reproduced result from a prediction. Record accepted decisions below with a link to the evidence and a condition for revisiting them.

**Decision log**

Open. PostgreSQL is the first candidate for a shared store. No backend has been selected.
