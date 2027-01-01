# When is a small application enough?

January 1, 2027 · D2 follows the [snapshot demonstration](https://github.com/vlad-ko/synaplicity/pull/59). [Frozen protocol](PLAN.md) · [Implementations](methods.mjs) · [Runner](run.mjs)

**A direct JavaScript scan won all six speed comparisons.** All three methods recovered the same supporting route IDs. Synaplicity required the least application code in this test, but its repeated preparation was expensive. Use the direct solution for this narrow task if your application already owns validation and history semantics.

## What changed for the user?

A collector and an independent probe support the same checkout incident. Set the collector aside and the probe still supports it. Later, a notice withdraws the probe. A reviewer opening the earlier view must still see its support. Someone reading the corrected view must see none. A reversal restores it. A fork adds a separate check without altering the original.

We repeated that pattern with a transcript, a witness and additional intermediate dependencies. No method changed between domains. These are invented graphs. No method inferred the meaning of a conversation. We checked visible routes under two views, not general access control.

## D2 results

Frozen at [a19a0c3](https://github.com/vlad-ko/synaplicity/commit/a19a0c3d8134c421ced837a3a452f4c887503cfc) before deriving three seeds. All three first runs completed within their limits. 22,680 route-list comparisons passed, including repetitions. There are 1,260 generated question positions before multiplying by two sources, three methods and three rounds. The schedule intentionally repeats some questions.

Median milliseconds for a batch of 70 questions, including reopening the source, checking IDs and constructing the query representation. Each cell pools 18 samples across seeds, transports and rotations. Lower is faster.

| Case | Primary routes | Direct JS | SQLite queries | Synaplicity |
|---|---:|---:|---:|---:|
| Checkout | 8 | 0.49 | 19.15 | 7.38 |
| Checkout | 128 | 2.65 | 19.39 | 63.92 |
| Checkout | 1,024 | 20.51 | 155.04 | 444.76 |
| Dialogue | 8 | 0.40 | 4.55 | 7.30 |
| Dialogue | 128 | 3.66 | 37.00 | 94.26 |
| Dialogue | 1,024 | 28.84 | 336.34 | 845.08 |

The direct method took 21 nonblank lines, the relational implementation 34 and the Synaplicity wrapper 9, counting comments and excluding imports, shared harness and library code. The wrapper delegates revision validation, ancestry, withdrawals and support tracking. The other methods exploit constraints on valid inputs. SQLite builds its own in-memory index after import. Synaplicity also computes information the scorer discards. These figures compare specific implementations and include runtime warmup. They do not measure engineering hours, reliability in production or the relative ability of AI systems. One agent wrote all three.

## D3 · Follow-up after seeing D2

We suspected view preparation because 829 ms of the largest dialogue batch went to the read phase at the median. In a separate run on seed 2711227453 we [retained prepared comparisons](reuse.mjs) per immutable history, revision, disclosure step and visibility filter. Each temporary omission still gets evaluated. Across four samples per method and size, the 1,024-route checkout batch fell from 453.79 to 127.50 ms and dialogue from 801.65 to 200.23 ms. Both variants matched all expected routes across 3,360 reads combined. This isolates a useful reuse opportunity. The direct scan still deserves a place in the next comparison. Cache size and changes to permissions or model versions need separate tests.

## D4 · How a source can fool every method

D2 cut off the history before the withdrawal. The host's ordered ID check detected every truncated input. If the host quietly substituted the older main revision, every implementation returned the probe as support. That answer is correct for the wrong revision.

We then removed only the withdrawal field, keeping every ID. In all 12 follow-up fixtures the ID check passed. All four implementations returned the stale route. A digest of the original serialized batches, retained separately in the test harness, detected all 12 changes and accepted every unchanged copy. This control assumes a trustworthy original and stable serialization. It cannot discover an event that was already absent when the original was captured.

**Proposed boundary.** Require a pinned input version and explicit coverage from the source. If the requested evidence cannot be recovered, report incomplete retrieval separately from an unsupported claim. Test pinning with a real upstream adapter and retention gaps before promising replay. Neither transport here simulates a distributed source.

## Reproduce

Node 24.24.0, SQLite 3.54.1, Linux x64, Intel Xeon Platinum 8573C. Python 3 generates the exploratory runner and aggregates measurements. Run inside a disposable copy of this directory in the repository. Keep the committed outputs for comparison.

```sh
for seed in 2711227453 2167718945 3470276515; do
  timeout 120 node run.mjs "$seed" > "$seed.jsonl" || exit 1
done
python3 explore.py
node explore.mjs 2711227453 > reuse.jsonl
python3 report.py
```

[Seed one](2711227453.jsonl) · [Seed two](2167718945.jsonl) · [Seed three](3470276515.jsonl) · [Follow-up](reuse.jsonl) · [Follow-up changes](explore.py) · [Scoring](report.py)

Next, challenge all three paths with a second correction policy and a different upstream schema. Freeze the change request separately. Count defects, application changes and time to correct replay with independent implementers. Keep the simple path if it stays easier to maintain.
