# Synaplicity

Synaplicity stores and retrieves versioned records across alternative histories. Start from a saved revision, change one thing on a new path and return to either history. The goal is to pay for what changes while keeping the original easy to retrieve.

[Project goals and boundaries](docs/charter.md) · [Storage benchmarks](docs/storage-benchmarks.md) · [Native engine research](docs/native.md) · [Reopen a saved history](docs/history.md)

[Independent architecture review · frozen source, reproduction steps and open questions](docs/independent-review.md)

*A memory engine for what if.*

The [history module](docs/history.md) saves revisions and forks. The example below evaluates temporary changes over a fixed snapshot.

## What if one of them lied?

A courier is dead. Five people had keys. Four have alibis. Set aside **one source** and reopen three alibis. Can you find it?

From the repository root, serve the fictional case locally with Python 3. The browser runs the same [reader](src/query.mjs) as the command line. No account, packages or model needed.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [Case 01](http://127.0.0.1:8000/examples/platform/). Inspect the query beside the result. To make it yours, change one dependency in [case.mjs](examples/platform/case.mjs) and reload. For example, give the lift its own clock by treating its time as independent. Which alibi now survives?

## Where the engine fits

The engine evaluates explicit dependencies at a chosen point in history. The intelligence layer chooses questions, supplies interpretations and judges significance. The interface lets a person explore the answer. These roles can share a process.

Today the local reader accepts structured requests and a limited SQL-like language. A separate history module persists records. The browser case lets you challenge one source at a time. [Prepare a view](docs/prepared.md) to compare multiple withdrawals in a single call. Discovery of significant assumptions belongs to the caller.

**Ridiculously fast. Intimately familiar.** That’s the design goal. Run the [comparison benchmark](benchmarks/platform.mjs) to measure in-memory evaluation. Use the [history benchmark](https://github.com/vlad-ko/synaplicity/pull/33) for storage costs.

[Replay a rollback in three queries](docs/start.md) with Node.js 24. [Unspoken Geometry](https://github.com/vlad-ko/unspoken-geometry) uses the reader to explore how people interpret the same conversation.

## Find your way around

- [Would this help with my data?](docs/use-cases.md) Compare a case file with an outage and see where your existing database fits.
- [Ask a question](docs/queries.md) using SQL-like text or JSON. [Connect an application or agent](docs/host.md).
- [Save a history in SQLite](docs/history.md) or explore the [storage design](docs/design.md).
- [Why we built it](docs/start.md#why-keep-the-alternatives) and [what we borrowed from research](docs/research.md).
- [Roadmap](docs/roadmap.md) · [Contribute a case](CONTRIBUTING.md)
