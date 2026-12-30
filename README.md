# Synaplicity

*A memory engine for what if.*

Synaplicity is an experimental embedded storage engine for multidimensional possibility spaces. Define the choices, record a constraint and query the combinations that remain at any saved version.

[Try the 17 billion example](docs/spaces.md) or run it in memory with Node.js 24.

```sh
node examples/space.mjs
```

The separate evidence reader explains how a decision was reached. [Replay a rollback in three queries](docs/start.md) to see which explanations survive when a source is set aside.

## Find your way around

- [Would this help with my data?](docs/use-cases.md) Compare a case file with an outage and see where your existing database fits.
- [Ask a question](docs/queries.md) using SQL-like text or JSON. [Connect an application or agent](docs/host.md).
- [Save a history in SQLite](docs/history.md) or explore the [storage design](docs/design.md).
- [Why we built it](docs/start.md#why-keep-the-alternatives) and [what we borrowed from research](docs/research.md).
- [Roadmap](docs/roadmap.md) · [Contribute a case](CONTRIBUTING.md)

The API is evolving. Our goal is an AI-native layer where a person can inspect and rerun the exact query an agent used. The evidence reader is read-only. The space API writes to a local SQLite file or memory.
