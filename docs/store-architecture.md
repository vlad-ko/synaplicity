# Synaplicity store architecture

**Shared backend proposal · opened 27 December 2026**

The [storage charter](charter.md) defines the engine independently of this adapter proposal. Use the [history workload](storage-benchmarks.md) before attributing a limit to a database or runtime.

Should the first shared store run on ordinary PostgreSQL? What would justify moving part of Synaplicity into an extension?

A timeout occurred at 09:54. The on-call engineer saw it at 10:04. We imported the incident report on Friday. Which of those times belongs in the database?

All three. Now try reconstructing the decision the engineer made at 10:03.

## Working proposal

Keep the portable library and SQLite reference. Test a single service with several users before adding another adapter. PostgreSQL is a candidate if a shared workload warrants it. The idea we borrowed from [TimescaleDB](https://github.com/timescale/timescaledb) was to add a specialized capability to a database people already operate. Whether any code needs to run inside the database is a separate question.

## What runs today

The [reader](queries.md) accepts text and JSON. [SQLite](history.md) persists ordered batches. A fork pins its parent revision. Loading rebuilds indexes in memory and reading materializes the selected path. The application supplies permissions and rules.

The earlier review flagged a transition from `needs-review` to `unsupported`. The [comparison query](queries.md) now labels it `review`. The reader still needs an independent answer key. No PostgreSQL adapter or shared service ships with the library.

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

A simpler alternative deserves a test. Keep the current immutable JSON batches and rebuild a relational index from them. Which operation would force us to make individual rows authoritative?

## One test every candidate must pass

Use the [two-signal incident exercise](design.md#implementation-checks). It is separate from the [introductory rollback](start.md). A queue signal occurs and becomes known at 09:52. A timeout occurs at 09:54 and becomes known at 10:04. The release is at 10:00. Import both observations later. The fictional rule `two-signals-v1` requires both distinct pre-release signals within an inclusive window ending at the decision. Count by occurrence time after filtering by disclosure.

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

Measure SQLite first. If it hits a workload limit, compare plain PostgreSQL. Require identical permitted results and source IDs. Test competing writers, same-time forks and restricted inputs. For passing designs, report cold reopen time, p95 review and impact latency, bytes added per fork and restore effort. Record dataset size, branch depth, hardware and versions. Try a specialist backend only against a specific weakness. Consider a native extension if profiling locates a bottleneck that ordinary SQL and indexes cannot reasonably address.

## First review

Please propose the smallest schema that passes the incident test. Walk one write and one historical read through it. Give a counterexample that breaks the proposed design and identify the cheapest test that would settle the dispute.

Use the [shared storage epic](https://github.com/vlad-ko/synaplicity/issues/14) for discussion. Cite the revision reviewed. Distinguish a reproduced result from a prediction. Record accepted decisions below with a link to the evidence and a condition for revisiting them.

**Decision log**

The local adapter uses SQLite. The shared backend decision remains open.
