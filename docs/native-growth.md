# When does an incremental index pay for itself?

**Decision.** Keep the portable reader as the default. Continue native research for frequently revisited, growing histories. Ship neither a fixed switching threshold nor a claim that the runtime alone caused the difference.

## The change

[followExpansion](../experiments/native/expand.mjs) attaches to one trusted history. Calling sync() publishes each unseen commit to a [native reader](../experiments/native/expand.cpp) in order. A revision becomes readable only after its full batch succeeds. The old path remains readable. A malformed new batch rolls back its internal nodes, roots and records. Previously published commits survive. The reader keeps its compact key dictionary, copies new paths through the index and shares the rest. Growing vectors can still reallocate. The experiment retains the original history and a native copy of the serialized data.

The same 256-key and 65,536-record limits from the [fixed reader](native-expansion.md) apply. The optional reader uses JSON-compatible data, has no visibility policy and depends on the portable history for validation. This test covers sequential operations in memory. It makes no durability, concurrency or crash-recovery claim.

## Measured workload

On the OpenAI-hosted development workspace, Linux x64 reported an Intel Xeon Platinum 8573C, Node 24.24.0 and g++ 14.2.0. The host was not reserved for benchmarking. We did not control CPU frequency, cache state or machine scheduling. [Raw observations](../experiments/native/growth-linux.jsonl) include environment metadata, run order, checksums and peak process memory. These measurements are separate from CI and the deployed site.

Run `node experiments/native/growth.mjs` on little-endian Linux with Node 24 and g++ supporting C++17. The [harness](../experiments/native/growth.mjs) rotates method order across four rounds. Each of 48 fresh worker processes first validates the entire workload, requests GC, then times another replay including reader setup. Compilation, module imports, fixture construction and correctness checks are excluded.

One report branches into eight alternative histories. Sixteen rounds add 128 corrections. Each new notice retracts the preceding notice or the original report. A related record references the new notice and its predecessor. The timed path validates and appends batches, synchronizes the reader and retrieves that record with both inputs. Every fourth read revisits a saved pin. At one read per change only the newest pin is requested. Verification separately checks every past revision and the reversal sequence. Timing excludes deciding which claims survive.

Median elapsed milliseconds for the **whole trace** with observed ranges in parentheses. Lower is better.

| Reader | 1 read per correction | 10 reads | 100 reads |
|---|---:|---:|---:|
| Portable get | 6.38 (3.74–7.75) | 20.84 (16.98–41.46) | 142.15 (132.75–249.09) |
| JS map snapshot | 9.87 (5.15–14.98) | 12.49 (11.75–20.88) | 85.71 (55.35–135.54) |
| Incremental native | 10.62 (4.84–62.08) | 17.94 (10.16–23.89) | 48.06 (42.08–59.06) |
| Native rebuild | 173.01 (96.77–234.95) | 153.92 (83.91–206.47) | 209.04 (142.86–278.55) |

Median peak RSS at 100 reads was 53.3 MiB for direct reads, 54.7 MiB for snapshots, 50.4 MiB for incremental native and 63.3 MiB for rebuilding. These include the Node runtime and verification pass. Logical native nodes and roots occupied 17,488 bytes, excluding spare capacity, payloads, dictionary and allocator overhead.

## Interpretation

Incremental updates beat full native rebuilds in every paired round. At 100 reads per correction the incremental reader also beat both JavaScript methods in all four rounds. At lower ratios the leading method varied. One short incremental run took 62 ms and another 4.8 ms. The broad ranges make precise crossover estimates unreliable.

The inexpensive JS snapshot control copies a map per pin and shares prepared strings. Its setup scales with visible IDs. The direct reader clones individual records. This compares complete strategies, not languages or SQLite performance. The next useful comparison varies branch depth, unique key count and payload size, with a JavaScript incremental index using the same encoding. Dedicated hardware becomes useful before making tail-latency promises or interpreting small differences.
