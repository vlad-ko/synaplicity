# Save and reopen a history

[All guides](README.md) · [Walkthrough](walkthrough.md) · [Host contract](host.md)

A reviewer tries two possible explanations for a late shipment. Tomorrow they want to reopen both and see the same evidence they saw today. To do that, keep the history together with the revision number for each answer. A path name alone can move as new reports arrive.

Use an in-memory history while you are exploring. Export a JSON packet to transfer a complete history, or use SQLite to reopen it across processes.

## Start with one saved revision

Run this as an ES module at the repository root with Node.js 24. The scan occurred at step 1 and became available at step 2. The second commit records a possible explanation for that difference.

```js
import {history,restore} from './src/history.mjs';
const h = history('warehouse','minute');
const first = h.append({path:'main',parent:null,records:[
  {id:'scan',kind:'source',known:2,occurred:1,data:{text:'Outbound scan',by:'Door 7'}}
]});
h.append({path:'delayed',parent:first,records:[
  {id:'delay',kind:'assumption',known:2,data:{text:'Clock runs slow',by:'Reviewer'}}
]});
const reopened = restore(JSON.parse(JSON.stringify(h)));
console.log(reopened.query(first)('SELECT id FROM warehouse ON main AS OF 2').rows);
```

Expect only `scan`. Revision numbers start at 1 within a history. Keep the file identity with a revision number. An unrelated copy may assign the same number to another write.

- Supply a null parent for the first batch. To extend a path, supply its current `head(path)`. An outdated parent on an existing path fails. Reload before reconciling a concurrent edit.
- To branch, supply a new path and an existing revision. The first new disclosure starts the hypothetical path. Earlier queries use the parent. Split a batch at any point where a fork will be needed. Supply later events explicitly.
- Append in disclosure order. Occurrence times can be earlier. Each batch must contain at least one [record](host.md). Reference earlier IDs on that path. Corrections get new IDs.
- Use `query(revision,{rules,allow})` for a pinned reader. Register pure rules by version in the host. Missing rules leave a result for review. The default permits all records. Check access to the history and revision before issuing a reader.
- The JSON packet carries `format`, `dataset`, `unit` and an ordered `commits` array. Each entry contains `path`, `parent` and `records`. The version is `synaplicity/history-v1`. Full exports and `view` expose raw sources regardless of reader filters. Keep both inside the trusted host.

## Choose where to keep it

The JSON round trip above creates an independent copy. To use a common driver interface, [openMemory](../src/backend.mjs) provides a disposable store with the same append, load and close operations as SQLite.

For disk storage use `openHistory(filename,dataset,unit)` from [sqlite.mjs](../src/sqlite.mjs). Call `db.append(batch)` to write. `db.load()` returns a detached in-memory history. Edits to that copy stay in memory. Close the database in a `finally` block. See the [working example](../examples/history.mjs).

## Reopen two versions in separate processes

In this example, a witness places a van at the exit around 20:58. A camera shows 21:02. The reviewer saves one branch assuming a four-minute clock error and another assuming the camera was on time. A maintenance report arrives later on the original path.

Run the example with Node.js 24 from the repository root. Each invocation starts a fresh process. Node may print a SQLite warning on standard error.

```sh
casefile="$(mktemp -d)/depot.sqlite"
node examples/history.mjs "$casefile" init
node examples/history.mjs "$casefile" "REVIEW agreement IN depot ON fast-clock AS OF 45"
node examples/history.mjs "$casefile" "REVIEW agreement IN depot ON on-time AS OF 45"
node examples/history.mjs "$casefile" "IMPACT w1 IN depot ON fast-clock AS OF 45"
```

Read `state.value` on the row with ID `adjusted`. The two readings are minutes after midnight. Subtracting the offset gives 1258 (20:58). Keeping the camera time gives 1262 (21:02). The witness gave an approximate time. Matching minutes cannot identify the van. Withhold the interview and the comparison loses support on the fast-clock path. The adjusted camera reading still has both inputs.

| Revision | Path | Parent | New records |
| --- | --- | --- | --- |
| 1 | main | none | Evidence through minute 45 |
| 2 | fast-clock | 1 | Four-minute offset and its consequences |
| 3 | on-time | 1 | Zero offset and its consequences |
| 4 | main | 1 | Maintenance report at minute 90 |

A cutoff of 90 on either clock path still excludes the maintenance report. Revision 4 lies outside both paths. The [tests](../tests/history.test.mjs) also cover two writes at the same instant.

## Read one stored record

`store.get(revision, id)` returns an independent copy of the original record, or null for an absent ID on that revision. An unknown revision throws. Call it on a history or on the result of `db.load()`. The path index follows pinned parent boundaries and returns the stored row without assembling a snapshot. Work depends on the number of paths crossed and the size of the returned row.

Like `commit`, this is trusted host access to raw data. It ignores disclosure times, visibility policies, rule evaluation and temporary omissions. Use the scoped reader for untrusted callers. A missing record and a withdrawn source are distinct.

## Compare, correct and revisit

These operations read raw history, including records a host policy may hide. Keep them inside a trusted application. For a limited view, authorize the revision and use the [reader](host.md).

### What changed between branches?

`store.diff(left, right)` walks back to the last common revision. It returns that revision number and the commits unique to each side, in forward order. Siblings may use the same ID for different records. Compare both sides before interpreting what a change means.

### How do I record a correction?

Append a new source with `data.retracts` set to the ID of an earlier source on the same path. A later notice can withdraw that correction in turn. If two independent notices withdrew one source, rescinding just one still leaves it withdrawn.

`store.withdrawals(revision, asOf)` returns excluded IDs at the chosen disclosure time. The host must combine them with temporary omissions for both [comparison](prepared.md) and [minimum search](minimum.md). See the [working example](walkthrough.md#save-the-two-alternatives). Raw reads and ordinary queries retain the original report. Older validators reject the optional retraction field.

### When should I prepare an index?

Start with `get` for occasional lookups. When repeatedly reading many older revisions, try `const read = store.prepareGet()` and call `read(revision, id)`. The prepared index covers the revisions present at construction. Rebuild it to include later commits.

Construction time and space grow linearly with revisions and records. A binary search over subtree ranges finds the visible occurrence in logarithmic time in the number of uses of that ID. Copying the returned row adds work proportional to its size. The [read benchmark](storage-benchmarks.md#mixed-revision-reads-and-an-independent-sqlite-baseline) includes the cost of preparation.

## Limits

One transaction publishes one batch. The four example batches do not form a single transaction. Loading rebuilds in-memory indexes. A fork shares the parent index up to its pinned revision. The file stores the shared records once. A full view materializes the selected path. Measure larger cases before using this design for long sessions.

This prototype assumes a trusted local file. It provides no tamper detection, encryption, authentication or network service. Use fictional data. The [lineage study](research.md) discusses why a saved comparison must retain both inputs, including when they happen to agree.
