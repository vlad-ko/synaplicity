# What should run in native code?

**Architecture decision, 30 December 2026.** Keep revision behavior independent of the storage driver. Develop a native index alongside the portable implementation. Keep SQLite as the durable reference while investigating a physical format. The first native result justifies testing the next layer. It says little about durable storage.

[All guides](README.md) · [Storage measurements](storage-benchmarks.md)

The investigation below follows one question through three stages. First we timed integer lookups. Then we returned evidence to the [application](native-expansion.md). Finally we measured what happens [between corrections](native-growth.md). Each stage includes work the previous one left out.

## What shipped

The [backend](../src/backend.mjs) owns replay, validation, stale-parent checks and cache invalidation. Callers can use the same append, load and close operations with a volatile driver or [SQLite](../src/sqlite.mjs). Existing SQLite files and callers require no migration.

```js
import {openMemory} from './src/backend.mjs';
import {openHistory} from './src/sqlite.mjs';

const db = openMemory('case','step');
// To persist the same operations use openHistory('case.db','case','step').
try {
  const revision = db.append({path:'main',parent:null,records:[
    {id:'report',known:1,kind:'source',data:{by:'studio',text:'Live'}}
  ]});
  console.log(db.load().get(revision,'report'));
} finally { db.close(); }
```

A trusted synchronous driver binds one dataset and unit. Its scan(after, visit) supplies one consistent, contiguous prefix after the supplied revision in increasing order, calling visit(revision, commit). Its transaction(work) serializes writers before the refresh, runs work once and publishes atomically or rolls back and throws. insert(revision, commit) stores a detached batch inside that transaction. close() releases resources. Persistent drivers also need metadata checks, crash recovery and reopen tests. The [contract tests](../tests/backend.test.mjs) include simulated publication failure, missing revisions, competing file handles and recovery. No claim of crash safety follows from orderly close and reopen alone.

## Research question

The [prepared index](history.md) covers a fixed collection of revisions. Can we keep historical point reads cheap as new versions arrive without rebuilding that collection?

[Driscoll, Sarnak, Sleator and Tarjan](https://www.cs.cmu.edu/~sleator/papers/Persistence.htm) describe persistence in the sense of retaining access to earlier versions. [MIT's persistent tree notes](https://courses.csail.mit.edu/6.854/13/Notes/n2-persistent.html) explain path copying. We adapt that established technique to an eight-level binary tree over 256 integer keys. Each change retains one new root and copies eight nodes, sharing untouched subtrees. This costs 68 bytes per version in the two packed arrays plus a 12-byte initial sentinel. This fixed key space gives a predictable cost. It cannot represent the full product record model.

## Experiment

Run from the repository root on little-endian Linux with Node 24 and g++ supporting C++17.

```sh
for run in 1 2 3 4 5; do node experiments/native/run.mjs; done
```

The [harness](../experiments/native/run.mjs) creates a shared base of 256 slots and 32 branches of 1,024 edits. A slot holds an integer pointer to a report. Zero means withdrawn. A later edit may replace it. For every lookup an independent oracle walks parent links. The [C++ kernel](../experiments/native/index.cpp) and JavaScript typed arrays must match byte for byte across roots, nodes and 65,536 answers. Full-copy JavaScript and Node SQLite must return identical answers. Every timed batch has a checksum. The temporary binary image is a test fixture, with no recovery or format guarantees.

Linux x64, Xeon Platinum 8573C, g++ 14.2 -O3, Node 24.24.0, SQLite 3.54.1. Medians of five fresh processes. Each lookup figure is based on eleven batches after three warmups, with 65,536 randomized reads per batch. Ranges show process variation. Build covers initial allocation and all writes including one SQL transaction, excluding compilation, input generation, trace transfer and verification.

| Implementation | Build ms | Lookup ns | Range ns | Array or page bytes |
|---|---:|---:|---:|---:|
| C++ path copying | 6.46 | 18.5 | 16.5–21.1 | 2,245,644 |
| JS path copying | 7.51 | 49.3 | 40.8–56.8 | 2,245,644 |
| JS copying all slots | 103.42 | 23.1 | 21.1–24.3 | 33,817,600 |
| Node SQLite | 41.35 | 6,680 | 6,482–8,461 | 516,096 |

The packed comparison holds index shape and bytes constant. C++ read about 2.7 times faster in these separate loops. No JS-to-native call was timed. Full copies deliver competitive read latency at about 15 times the packed array space. SQLite uses the fewest counted bytes. Pages and array lengths exclude allocator and runtime overhead. The SQL reader uses a prepared primary-key predecessor query and a second query for inherited values when needed. It exploits the known branch layout. Its timing includes bindings and result conversion. This cannot isolate SQLite internals. The harness uses a fixed implementation order and repeated warm keys. Build times varied widely.

## Does the advantage reach an application?

**Decision.** Keep the current portable reader for the station investigation. The isolated C++ lookup advantage disappeared when the application requested detached records. Batching and reusing buffers recovered most of the cost. A native index alone does not justify a new deployment dependency here.

The [investigation](https://github.com/vlad-ko/unspoken-geometry/blob/21a7aded094656e8cd565a29544b2cf5ee99fb9456f622ecf7d31b21c536c8fb/public/platform/case.mjs) can run its evidence inspector against interchangeable readers. The [replay](../experiments/native/case.mjs) imports that actual module from a trusted sibling checkout. Use the commit above for reproduction. No application code is fetched at runtime.

```sh
for run in 1 2 3; do node experiments/native/case.mjs ../unspoken-geometry; done
```

Use Node 24, little-endian Linux and g++ as above. The [binding](../experiments/native/bridge.cpp) compiles in a temporary directory. It prefers installed Node headers and includes minimal ABI declarations for a runtime-only installation. The [record adapter](../experiments/native/records.mjs) maps string IDs to slots, encodes each batch as internal edits, and exposes only its final root. The C++ and JS prototypes use the same packed layout. Native calls pass integer pairs through Node-API. JavaScript retains the payloads and returns structured clones. The reuse variant overwrites the first half of a private input buffer and caches widths up to 64. Calls are synchronous.

The public case has 22 records at four pins. Five people times 128 evidence selections times four editions give 2,560 inspections. Each reader must match the default inspector's proof, route IDs, flags and records for every request before timing. Additional tests cover missing IDs, sibling collisions, mutation isolation and a reversal. The inspector fetches distinct premises once. Support search and result assembly remain in JavaScript. Timings exclude UI rendering, network, initial module loading, compiler startup and durable storage.

| Reader | Setup µs | Inspector median µs | Inspector p95 µs | One record µs | Four, per record µs | 64, per record µs |
|---|---:|---:|---:|---:|---:|---:|
| Portable get | 14 | 13.69 | 25.20 | 2.49 | 2.39 | 2.81 |
| Portable prepareGet | 340 | 13.29 | 22.50 | 2.13 | 2.30 | 2.61 |
| Packed JS | 591 | 12.15 | 23.71 | 2.24 | 2.35 | 2.65 |
| Native per key | 178 | 17.81 | 31.24 | 3.54 | 3.61 | 4.18 |
| Native batch | 95 | 15.93 | 27.71 | 3.17 | 2.77 | 2.91 |
| Native batch with reuse | 123 | 13.78 | 24.98 | 2.24 | 2.17 | 2.73 |

Medians across three fresh processes on the same Node 24.24 Linux environment. Each process rotates readers for 21 measured rounds after three warmups. Inspector percentiles are over round averages per inspection, not individual request tails. The width tests repeat four actual source IDs for 1,024 records per round. Setup starts with a validated packet or restored store, excludes compilation and counts one construction per process in fixed order. Each packed index uses 1,508 bytes for nodes and roots. This excludes JS dictionaries, payloads, temporary buffers and runtime overhead. Peak process memory was not measured. Treat small differences cautiously. The direct reader medians ranged from 12.57 to 15.16 µs and native reuse from 13.39 to 13.81 µs.

This is a fixed read replay with a 256-ID prototype limit. The application selects evidence and computes withdrawals using its portable store. Only raw route and premise retrieval crosses the boundary. A useful next test is to move a complete bounded operation across once, then measure growing histories under interleaved corrections and reads.

## Complete retrieval in one call

The [follow-up experiment](native-expansion.md) moves record bodies and direct reference retrieval into the native reader. A two-read JavaScript control with pre-encoded records captures most of the improvement. Keep the simple reader for small interactive cases.

## Promotion criteria

1. Replay actual investigation history through the public API with real IDs, evidence references, reversals, nested forks and sparse values. Test single reads and batches through a native binding. Include host conversion, setup, mixed appends and reads, and p95 latency.
2. Compare against portable prepared reads and direct native SQLite using the same records and durability. Track total process memory, bytes written and cold recovery. Keep the browser client on the portable path.
3. Test a versioned append log and rebuildable index separately. Require interruption tests around publication, corruption detection, compatibility with earlier histories and a recovery path before considering a new default. Choose Rust or C++ for that work based on integration, maintainability and measured results. The prototype uses the available C++ compiler.

Until these checks pass, the native code remains an isolated experiment. Unspoken Geometry continues to use portable Synaplicity.
