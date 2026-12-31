# Synaplicity

**How can a data store adapt its connections through experience while preserving the original evidence?**

A sentence you heard yesterday can take on a different meaning after a conversation today. The words are exactly as you remember them. What changed is how they connect to everything else you know.

Synaplicity is research into **digital neuroplasticity**. Our ambition is to build a memory engine where connections between records can form, strengthen or weaken as new evidence arrives. A developer should be able to return to any point in that history, change one assumption and follow a different path without losing the original.

*Ridiculously fast. Intimately familiar.*

## What if one of them lied?

A courier is killed at 21:10. Five people have keys to the vault. Four have alibis. Can you reopen three of those alibis by questioning a single source?

[Try the investigation in Unspoken Geometry](https://unspoken-geometry.vercel.app/). Select a person to see the evidence behind their alibi. Set a source aside, then restore it.

<details>
<summary>Why one source matters</summary>

The gate, lift, ticket machine, locker and café camera all use the station clock. If the clock is unreliable, none of those five reports can establish the time on its own.

Dee also appeared in a live interview. That gives her a second way to establish where she was. Now read the studio update. Would the same correction have mattered if you still trusted the station clock?

</details>

This investigation explores one part of that vision. What happens when a connection you relied on no longer holds?

In the current prototype, the app supplies the reports and the links between them. Synaplicity preserves each version and checks which alibis still have support. The investigator decides whether to trust the clock and what to do next.

## Try the same change in code

The JavaScript library runs in memory in a browser or Node.js. In Node.js you can also [save a history in SQLite](docs/history.md). The [native engine](docs/native.md) is experimental.

Run this example from the repository root with Node.js 24. No package installation is required.

```sh
node --input-type=module <<'JS'
import { investigate } from './examples/platform/case.mjs';

for (const without of [[], ['clock'], ['clock', 'call'], []]) {
  const { alibis } = investigate(without);
  const names = alibis.filter(person => person.supported).map(person => person.name);
  console.log(names.join(', ') || 'No supported alibis');
}
JS
```

```text
Ada, Ben, Cy, Dee
Dee
No supported alibis
Ada, Ben, Cy, Dee
```

Each call asks a new question about the same records. The last call recovers the first answer because the previous calls wrote nothing. The [walkthrough](docs/walkthrough.md) takes the next step. Save a correction, branch from the original and read all three versions again.

For the smaller browser example, run `python3 -m http.server 8000 --bind 127.0.0.1` at the repository root and open [Case 01](http://127.0.0.1:8000/examples/platform/). The [full application](https://github.com/vlad-ko/unspoken-geometry) adds the studio update, alternate timing and shareable comparisons.

## When would I use this?

Consider an outage review. A timeout occurred before a rollback, but the trace reached the team afterward. An ordinary timeline can put both events in order. To review the decision fairly, you also need to know which reports had arrived and whether they shared a source. [Replay that incident](docs/start.md) or [compare the approach with your existing database](docs/use-cases.md).

## Documentation

| If you want to… | Start here |
|---|---|
| Build a first example | [One case, three versions](docs/walkthrough.md) |
| Integrate a reader or save data | [Host contract](docs/host.md) · [History and SQLite](docs/history.md) · [Query reference](docs/queries.md) |
| Understand the architecture | [Storage charter](docs/charter.md) · [Roadmap](docs/roadmap.md) |
| Evaluate performance | [Benchmark guide](docs/storage-benchmarks.md) · [Native experiments](docs/native.md) |
| Review or contribute | [Independent review brief](docs/independent-review.md) · [Contributing](CONTRIBUTING.md) |

[Browse all guides by task](docs/README.md)
