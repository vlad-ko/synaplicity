# Reopen an earlier decision

A later check found the camera on time. Which evidence did the reviewer have when they tried a four-minute correction?

Run the example with Node.js 24 from the repository root. Each invocation starts a fresh process. Node may print a SQLite warning on standard error.

```sh
casefile="$(mktemp -d)/depot.sqlite"
node examples/history.mjs "$casefile" init
node examples/history.mjs "$casefile" "REVIEW agreement IN depot ON fast-clock AS OF 45"
node examples/history.mjs "$casefile" "REVIEW agreement IN depot ON on-time AS OF 45"
node examples/history.mjs "$casefile" "IMPACT w1 IN depot ON fast-clock AS OF 45"
```

Read `state.value` on the row with ID `adjusted`. The corrected minute is 1258 (20:58) with the offset and 1262 (21:02) without it. The witness gave an approximate time. Matching minutes cannot identify the van. Withhold the interview and the comparison loses support on the fast-clock path. The adjusted camera reading still has both inputs.

| Revision | Path | Parent | New records |
| --- | --- | --- | --- |
| 1 | main | none | Evidence through minute 45 |
| 2 | fast-clock | 1 | Four-minute offset and its consequences |
| 3 | on-time | 1 | Zero offset and its consequences |
| 4 | main | 1 | Maintenance report at minute 90 |

A cutoff of 90 on either clock path still excludes the maintenance report. Revision 4 lies outside both paths. The [tests](../tests/history.test.mjs) also cover two writes at the same instant.

## Store a history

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

For disk storage use `openHistory(filename,dataset,unit)` from [sqlite.mjs](../src/sqlite.mjs). Call `db.append(batch)` to write. `db.load()` returns a detached in-memory history. Edits to that copy stay in memory. Close the database in a `finally` block. See the [working example](../examples/history.mjs).

## Read one stored record

`store.get(revision, id)` returns an independent copy of the original record, or null for an absent ID on that revision. An unknown revision throws. Call it on a history or on the result of `db.load()`. The path index follows pinned parent boundaries and returns the stored row without assembling a snapshot. Work depends on the number of paths crossed and the size of the returned row.

Like `commit`, this is trusted host access to raw data. It ignores disclosure times, visibility policies, rule evaluation and temporary omissions. Use the scoped reader for untrusted callers. A missing record and a withdrawn source are distinct.

## Compare, correct and revisit

All three operations below are trusted raw history access. They include records hidden by a host policy. Apply authorization before exposing data. These functions operate on a portable history or the result of db.load().

- `store.diff(left,right)` walks back to the common revision, returning its number and two arrays of commits in forward order, each with its revision. It copies only divergent batches. Equal IDs on separate branches remain distinct. This describes recorded changes, leaving semantic equivalence to the caller.
- Append a source with `data.retracts` pointing at a source already present on this path. `store.withdrawals(pin, asOf)` scans newest first and returns excluded IDs at that disclosure time. A withdrawal can itself be withdrawn. Independent active notices still apply. The host must explicitly union these IDs with temporary omissions for both comparison and minimum search. Ordinary query, view and get continue to show the original records. Never publish a raw withdrawal list to restricted readers. Older validators reject the new optional field.
- `const read = store.prepareGet()` builds an optional in-memory index covering every revision currently present. Use `read(pin,id)` just like get. Rebuild to include subsequent commits. Preorder subtree ranges let a binary search find a visible record among disjoint uses of one ID. Construction and space are linear in revisions plus records. Lookup grows logarithmically with uses of the ID plus the cost of cloning the result. Prefer get for occasional local reads.

## Limits

One transaction publishes one batch. The four example batches do not form a single transaction. Loading rebuilds in-memory indexes. A fork shares the parent index up to its pinned revision. The file stores the shared records once. A full view materializes the selected path. Measure larger cases before using this design for long sessions.

This prototype assumes a trusted local file. It provides no tamper detection, encryption, authentication or network service. Use fictional data. The [lineage study](research.md) discusses why a saved comparison must retain both inputs, including when they happen to agree.
