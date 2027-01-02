# Synaplicity

**An open-source storage engine for information that keeps changing.**

We want developers to explore a million ways a story could unfold as easily as they query a single record today. Change an assumption, follow the consequences across competing explanations and return to the exact evidence behind an earlier decision.

*Ridiculously fast. Intimately familiar.*

## Why build it?

**Five devices agree on the time. They all checked the same clock.**

Imagine a missile warning appears on three screens. All three reports trace back to one message from a training exercise. A correction can retract the warning. It can’t undo the panic.

We want an application to expose that shared source **before someone acts**. Waiting for another report can also delay a genuine warning. A reviewer needs to see where each report came from, which ones repeat each other and what evidence is still missing.

### Could I build this with AI?

Yes. A small function can check a supplied set of reports. When a correction arrives, can you reproduce the original decision, test a different explanation on a fork and show exactly which sources still support each answer? [Run the comparison](docs/why.md) on a checkout outage and a station clock.

## Our research thesis

We call this research **digital neuroplasticity**. We think a store designed around evolving relationships can make it practical to ask what holds across many alternatives at once. Histories could share the evidence they have in common. A correction could update only the conclusions that depend on it. The engine could learn faster ways to retrieve familiar connections without giving a claim more weight each time someone repeats it.

The prototype preserves revisions and follows links the application supplies. It cannot uncover an origin nobody recorded. People and the applications they build decide which evidence to trust and when to act.

We’re working toward an embeddable engine that developers can use from different languages. The current prototype runs in JavaScript. The [decision history](CHANGELOG.md) explains why we kept the storage layer interchangeable and which performance claims changed under stronger tests.

The [research map](research/README.md) connects a public warning, a slow service, a conversation and a two-centimeter shift in a grappler’s position. Each tests a different part of the same ambition.

## Put the clock to the test

A courier is killed at 21:10. Five people have keys to the vault. Four have alibis. Set the station clock aside and three of those alibis fall apart. The interesting one is the fourth.

[Try the investigation in Unspoken Geometry](https://unspoken-geometry.vercel.app/). Select a person to see the evidence behind their alibi. Set a source aside, then restore it.

<details>
<summary>Why one source matters</summary>

The gate, lift, ticket machine, locker and café camera all use the station clock. If the clock is unreliable, none of those five reports can establish the time on its own.

Dee also appeared in a live interview. That gives her a second way to establish where she was. Now read the studio update. Would the same correction have mattered if you still trusted the station clock?

</details>

Unspoken Geometry supplies the reports and their connections. Synaplicity checks which alibis still have support under the assumptions you choose.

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

The station clock has a counterpart in incident response. A monitor, a pager and an AI summary can all repeat one observation. A team rolls back a deployment. Two minutes later, an independent trace arrives. It supports the diagnosis, but it arrived too late to inform the rollback.

[Replay the rollback](docs/start.md) to see what survives when you set the monitor aside. Then [compare the approach with your existing database](docs/use-cases.md).

## Help us test the thesis

Bring a case where a correction reaches further than you expected, or one where an ordinary database already does the job well. Both help us decide what deserves a place in the engine.

- **Developers** can [replace the station clock with a source from another domain](docs/walkthrough.md). Show us the application code you still had to write.
- **Researchers** can [challenge the storage design](docs/charter.md) with a workload where sharing breaks down, an index becomes expensive to maintain or explanations outgrow the results they describe.

Start with [invented records and a reproducible example](CONTRIBUTING.md).

## Documentation

| If you want to… | Start here |
|---|---|
| Build a first example | [One case, three versions](docs/walkthrough.md) |
| Integrate a reader or save data | [Host contract](docs/host.md) · [History and SQLite](docs/history.md) · [Query reference](docs/queries.md) |
| Understand the architecture | [Storage charter](docs/charter.md) · [Roadmap](docs/roadmap.md) |
| Catch up on the research | [Decision history](CHANGELOG.md) · [January retrospective](research/2027-01-01.md) |
| Evaluate performance | [Benchmark guide](docs/storage-benchmarks.md) · [Native experiments](docs/native.md) |
| Review or contribute | [Independent review brief](docs/independent-review.md) · [Contributing](CONTRIBUTING.md) |

[Browse all guides by task](docs/README.md)

## License and credit

Synaplicity is licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for project attribution and [third-party notices](THIRD_PARTY_NOTICES.md) for shared code. If you publish research using Synaplicity, please [cite the project](CITATION.cff) and include the revision you tested.
