# Could I build this with AI?

Yes. Try asking a coding assistant for a function that finds which explanations still have support. For a list of routes where every input on a route is required, this can be enough.

```js
const surviving = routes.filter(route =>
  route.refs.every(id => !omitted.includes(id)));
```

If you already have the right routes and omissions for each snapshot, use that function. The hard part begins when someone asks **which snapshot did we use when we made the decision?**

## Run the comparison

Run `node examples/why.mjs` from the repository root with Node 24. The [example](../examples/why.mjs) uses invented records. It checks two cases against the direct function in memory and after closing and reopening a temporary SQLite file. It removes the file when finished.

Imagine an on-call engineer sees a trace and an independent probe supporting a checkout outage. A colleague questions the collector. Later, the team learns the probe was pointed at staging. Can the engineer reproduce the original decision without letting the correction leak into the past?

| Revision | Known through step | Question | Supporting routes |
|---|---:|---|---|
| 1 | 1 | What did we have initially? | Trace and probe |
| 1 | 1 | Set the collector aside for this read | Probe |
| 2 | 2 | On a fork, suppose a separate check validates the trace. Keep the collector aside. | Separate check and probe |
| 3 | 2 | On the corrected main path, look back before the notice, still without the collector | Probe |
| 3 | 3 | Now include the notice, still without the collector | None |
| 3 | 3 | Trust the collector again | Trace |
| 1 | 1 | Replay the original decision | Trace and probe |

“None” means these reports no longer establish an outage. Checkout might still have failed. The reviewer's hypothetical check stays on the fork. The correction stays on the main path. An application can ask AI to explain those differences and link back to the recorded sources.

The second case uses the station clock, a camera and an interview. The same code handles the two cases because they share a dependency pattern. The author supplied that pattern. An omitted common source would still be missing.

## What did we actually compare?

The direct function receives hand-prepared snapshots as a correctness check. Synaplicity receives commits and reconstructs the records at a revision. The host supplies source links, combines saved withdrawals with temporary omissions and chooses the disclosure cutoff. All records in this demo are public. A real host must [authorize access](host.md) before exposing results.

Both approaches agree. This example establishes replay for these two histories. It does not measure development time, compare language models or demonstrate arbitrary external stores. If an existing application already provides these semantics reliably, integrating another engine may add little.

## What happened when we gave the application the whole history?

In a [three-way pilot](https://github.com/vlad-ko/synaplicity/tree/f0ca5706a1a4b2bd6221677d3db3b1f1877ec95a/research/portable), the direct JavaScript application reconstructed the history itself and won all six timing comparisons. Synaplicity delegated more of the revision logic to the library. All three approaches agreed on the supplied evidence, including when we deliberately removed a correction and left its ID intact. A host needs a way to check that it retrieved the intended contents. The pilot used one author, so the question of development effort remains open.

## How to test whether the dependency pays for itself

Give two teams the same AI tools, fixtures and time budget. One can use its preferred database and libraries. The other can also use Synaplicity. Freeze both implementations before revealing a new correction, an older query, a restricted reader and a second data source. Require exact supporting IDs and no unauthorized disclosures. Count the changes each team makes to application code, time to pass the new cases, operational cost and failures after reopening. Publish both solutions. If the direct approach is as reliable and easier to maintain, recommend it for that workload.

See the [storage contract](charter.md#event-store-independence) and [history guide](history.md).
