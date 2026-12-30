# Count possibilities without storing every combination

One restriction can remove 17 billion combinations. The example below starts with 100 choices for each of two dimensions and ten million for a third. The first two determine whether the third is available at all.

Use Node.js 24 at the repository root. No packages or service are required. Choose a fresh file. Each line opens the same SQLite file in a new process.

```sh
node space.mjs choices.sqlite "CREATE SPACE choices (a RANGE(100), b RANGE(100), c RANGE(10000000))"
node space.mjs choices.sqlite "EXPLAIN IMPACT INSERT INTO choices EXCLUDE WHERE a < 50 AND b < 34"
node space.mjs choices.sqlite "INSERT INTO choices EXCLUDE WHERE a < 50 AND b < 34"
node space.mjs choices.sqlite "SELECT COUNT(*) FROM choices AS OF VERSION 0"
node space.mjs choices.sqlite "SELECT COUNT(*) FROM choices WHERE a = 42"
node space.mjs choices.sqlite "SELECT * FROM choices WHERE a = 42 AND c = 7 LIMIT 3"
```

| Step | Expected result |
| --- | --- |
| Create | Version 0 has 100,000,000,000 combinations. |
| Preview | 50 × 34 × 10,000,000 would disappear. Version 0 still applies. |
| Commit | Version 1 has 83,000,000,000 left. |
| Revisit | Version 0 still has 100,000,000,000. |
| Filter | For a = 42, 66 values of b remain, giving 660,000,000 combinations. |
| Sample | The first three rows have b = 34, 35 and 36. |

Use [the in-memory example](../examples/space.mjs) to repeat the exercise without a file. In JavaScript, import `openSpaces` from [the storage module](../src/space.mjs), call `db.execute(sql)` and close the handle in a finally block. Counts use BigInt. The CLI emits them as decimal strings so JSON consumers keep every digit.

## Statement contract

- Each named space starts at version zero with 1 to 256 dimensions. RANGE(n) contains integers from zero through n − 1. Sizes and constants must fit a JavaScript safe integer. Names are case-insensitive ASCII identifiers.
- Predicates compare a dimension with a nonnegative integer using =, <, <=, > or >=. Join them with AND. Multiple comparisons on the same dimension intersect. Repeat INSERT for separate exclusions. An empty or repeated exclusion affects zero combinations and still creates an audit version.
- A preview reads the latest committed version. Another writer can change it before insertion. The committed response gives the actual impact. Each statement commits separately.
- SELECT accepts an optional AS OF VERSION before WHERE. SELECT * requires LIMIT from 1 to 1000 and returns the first matches in schema order. The [parser](../src/space-language.mjs) rejects unsupported syntax. This is a SQL subset.
- A caller decides which combinations to exclude. A participant's interpretation in the [replay reader](queries.md) never silently removes an option.

## What grows

A node stores consecutive ranges of values with the same child. Each edge contributes its width times the child's count. The engine shares identical suffixes. An update copies changed nodes, stores an immutable root and commits both in one transaction. The original root remains readable. Filtered counts reuse one result per visited node within the query. An unfiltered count reads the saved total.

Darwiche and Marquis distinguish counting from enumeration in [A Knowledge Compilation Map, tables 4 and 5](https://arxiv.org/pdf/1106.1819). This experiment separates those workloads too. Its interval representation uses a fixed order. If ten pairs of binary values must match, putting the first member of every pair before all their partners forces the index to remember many partial assignments.

```sh
node --test tests/space.test.mjs
node examples/space-bench.mjs
```

The [benchmark](../examples/space-bench.mjs) splits the last dimension into seven ten-way dimensions. It times 101 first writes to fresh local SQLite files after setup, including commit with WAL and synchronous FULL. It measures stored and filtered counts separately. The ordering case reports total write time and nodes across all versions, including terminals. Compare results on the same machine. Filesystem caching and synchronization affect timings.

Use trusted local files. There is no automatic ordering, schema evolution, deletion of older roots, unrestricted SQL or general solver. Highly coupled constraints can require exponentially many nodes. The on-disk format is experimental. Keep these files separate from existing replay histories.
