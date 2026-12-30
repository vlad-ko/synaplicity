# Synaplicity

Synaplicity stores and retrieves versioned records across alternative histories. Start from a saved revision, change one thing on a new path and return to either history. The goal is to pay for what changes while keeping the original easy to retrieve.

[Project goals and boundaries](docs/charter.md) · [Storage benchmarks](docs/storage-benchmarks.md) · [Reopen a saved history](docs/history.md)

*A memory engine for what if.*

We rolled back at 10:05. The trace shows a timeout at 10:03. When did we get the trace?

At 10:07.

Synaplicity is a library for revisiting decisions. Keep the evidence behind each explanation, set one source aside and ask what still holds up at a particular moment. The original record stays intact.

[Try the rollback in three queries](docs/start.md). You’ll need Node.js 24.

## Find your way around

- [Would this help with my data?](docs/use-cases.md) Compare a case file with an outage and see where your existing database fits.
- [Ask a question](docs/queries.md) using SQL-like text or JSON. [Connect an application or agent](docs/host.md).
- [Save a history in SQLite](docs/history.md) or explore the [storage design](docs/design.md).
- [Why we built it](docs/start.md#why-keep-the-alternatives) and [what we borrowed from research](docs/research.md).
- [Roadmap](docs/roadmap.md) · [Contribute a case](CONTRIBUTING.md)

The API is evolving. Our goal is an AI-native layer where a person can inspect and rerun the exact query an agent used. The current reader is local and read-only.
