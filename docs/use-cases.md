# Would this help with my data?

If you want to know how many requests timed out, start with your monitoring system. If you want to know why the incident commander rolled back, start with the decision.

Suppose the alert, the incident summary and the agent’s report all cite one probe. Someone discovers the probe was faulty. Which conclusions have another reason to stand? Was that reason available when the team acted?

We want an application to answer that question without implementing its own rules for reconstructing history every time. The application still decides what counts as evidence.

## Same question, different work

| Where | What to change | What to inspect |
| --- | --- | --- |
| [Incident review](start.md) | Set the probe aside. | Find the first independent trace available to the team. |
| [Investigations and case development](witness.md) | Try a four-minute clock correction. | Which timestamps agree? Which accounts still depend on the same witness? |
| [Negotiation training](https://unspoken-geometry.vercel.app/position.html) | Replace a booking with a hold. | Follow each available plan back to the scheduling rule. |
| [Dialogue research](https://github.com/vlad-ko/unspoken-geometry) | Reveal a shared memory later. | Keep the first reading and inspect what the new context changes. |
| Supply planning, proposed | Change one supplier’s lead time. | Which delivery promises depend on that supplier, even through a subcontractor? |
| AI-assisted research, proposed | Withdraw a paper cited by several summaries. | Which statements have a remaining primary source? |

The first four are fictional exercises. You supply the links and rules. The reader cannot discover that two reports copied one another unless the data records the connection.

## What your database already does

These examples overlap. PostgreSQL, for instance, can also host time-series and vector extensions.

| Starting point | Useful operation | What the application still has to specify |
| --- | --- | --- |
| SQL, e.g. [PostgreSQL](https://www.postgresql.org/docs/current/queries-with.html) | Follow references with a recursive query. | Does a conclusion require every input or can either source support it alone? Which revision belongs to this scenario? |
| Document-oriented NoSQL, e.g. [MongoDB](https://www.mongodb.com/docs/manual/data-modeling/embedding/) | Keep related observations and their metadata in one document. | When three documents repeat one report, how should a correction affect each explanation? |
| Vector search, e.g. [pgvector](https://github.com/pgvector/pgvector) | Retrieve passages close to a query in embedding space. | Which passage actually supports the claim? Two similar passages might disagree or share a source. |
| Time series, e.g. [TimescaleDB](https://www.tigerdata.com/docs/learn/data-lifecycle/time-buckets/about-time-buckets) | Aggregate observations over a time window. | Which observations in that window had reached this reviewer before the decision? |

You can implement these rules in SQL or application code. [ProvSQL](https://provsql.org/docs/user/introduction.html) already tracks how input rows contribute to query results. [XTDB](https://docs.xtdb.com/intro/what-is-xtdb.html) distinguishes when data is valid from when the system recorded it. A person’s access to a report can follow a third clock.

The proposed benefit is a reusable way to combine those questions. Pin a revision, replay only the permitted evidence and return the surviving reasons when a premise changes. Today the reader can withhold a record or inspect a path you supply. The host still defines permissions and creates alternative paths. Arbitrary value substitution and a shared service remain [open work](roadmap.md).

## Bring a counterexample

Try the [minimal host](host.md) with a fictional record from your field. Name one conclusion that should change when you remove a source and one that should survive. If a simple query already answers both, show us that too. It gives us a useful comparison.
