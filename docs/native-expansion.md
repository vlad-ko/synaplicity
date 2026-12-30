# Fetch the route and its evidence together

**Decision.** Keep this bounded operation available for research. The portable browser reader remains the default. A repeated inspector lookup is a tiny fraction of an interaction. This experiment does not establish a visible improvement or a case for switching storage backends.

## What crosses the boundary

The first native binding returned integer positions. JavaScript still had to assemble the answer from separate reads of the routes and their premises. The [new C++ reader](../experiments/native/expand.cpp) owns a copy of serialized record bodies, their direct references and the packed index. One synchronous Node-API call receives a pinned revision and ordered IDs. It returns the requested records followed by distinct direct premises in first encounter order. Empty proofs skip the call. The host parses one JSON array and preserves support, omissions and corrections from the same case inspector.

This is a single level of explicit references. There is no recursive graph search or interpretation. The trusted [adapter](../experiments/native/expand.mjs) maps IDs and logical commits to internal slots, including the final edit of each atomic batch. The caller retains the original history. Neither the reader nor its internal transfer image enforces access policies. Use only validated, public, JSON-compatible data. The UTF-8 image is transient and has no recovery contract.

## Reproduce

Use Node 24 and g++ with C++17 on little-endian Linux. Provide the [matching Unspoken Geometry checkout](https://github.com/vlad-ko/unspoken-geometry/tree/a529d2601c118f8945e4cd071d18323fa5ae2396774c19d49090f7fa119348b5) as a trusted local sibling. The [harness](../experiments/native/inspection.mjs) imports the actual inspector.

```sh
node --test tests/*.test.mjs
for i in 1 2 3; do node experiments/native/inspection.mjs ../unspoken-geometry; done
```

Every reader must match the ordinary inspector for 5 people × 128 temporary evidence selections × 4 pinned editions. This includes routes, individual record contents, withdrawal flags and the minimum challenge. Separate tests cover sibling ID reuse, missing premises, ordered duplicates, Unicode, malformed frames and detached outputs.

## Results

Linux x64, Node 24.24.0, g++ 14.2 with -O3. Values are medians across three fresh processes. Each process rotates six readers over six warmups and 24 measured rounds. Percentiles refer to round averages per inspection, including proof evaluation, input conversion, result parsing and assembly. They do not estimate individual user latency. Setup counts a single reader construction in fixed order from an available packet or restored history. It excludes compiler startup, module loading, browser rendering, disk and network.

| Implementation | Setup µs | Median µs | p95 µs |
|---|---:|---:|---:|
| Browser algorithm in Node, two reads | 15 | 13.78 | 18.58 |
| Packed JS, two reads and per-record clones | 690 | 13.98 | 16.21 |
| Native index with buffer reuse and per-record clones | 191 | 13.71 | 16.51 |
| Packed JS, two reads with prepared JSON | 761 | 7.09 | 9.01 |
| Packed JS, one expansion with prepared JSON | 371 | 6.68 | 9.45 |
| Native index and bodies, one expansion with prepared JSON | 720 | 6.83 | 9.27 |

The packed JS control kept two reads while changing from per-record cloning to pre-encoded bodies and parsing a batch. That change captured most of the gain. Combining the reads helped less. The JS and C++ expansion ranges overlapped and their order changed between runs. The native expansion lost on setup against direct reads. The single JS expansion build ranged from 217 to 1,600 µs. Repeat with larger histories and a stable setup protocol before budgeting startup.

The 22-record fixture uses a 3,424-byte input image and 1,508 bytes of packed nodes and roots. Those numbers exclude the original history, native strings and vectors, JS dictionaries, result buffers and allocator overhead. The input image is temporary. Peak memory was not measured. The experiment is limited to 256 distinct keys, 65,536 edits, 64 MiB of input and 16 MiB per result. The index is fixed after construction.

## Next decision

Test amortization under changing histories. Measure preparation and invalidation with one, ten and hundreds of reads between corrections. Track process memory and preserve previous pins. The native path earns adoption only if it improves total workload cost and keeps the same public behavior.

[Growing histories experiment](native-growth.md) measures updates, setup and reads together. The optional incremental path keeps older pins available.
