# How many witnesses are there?

A proposed Unspoken Geometry experiment starts with 65,536 reports. Zoom out and the field collapses into three original sources. Withdraw the busiest source and 16,384 reports remain. Withdraw the smallest instead and 61,440 remain. Both cases leave two original sources. Repetition alone supplies no evidence of independent confirmation.

## First decision

Use grouped data for the simple scene. A general dependency engine has to earn its place on a harder version. The first question is whether we can afford to send every surviving ID to a renderer when only counts are visible.

Run the [benchmark](../benchmarks/echo.mjs) on Node 24.24.0 with the built-in SQLite module.

```sh
node --test tests/echo.test.mjs
node benchmarks/echo.mjs
```

Each report repeats exactly one source. The fixture assigns 12 of every 16 to A, three to B and one to C. Compare a grouped JavaScript array, indexed SQLite in memory via node:sqlite, and the prepared positive graph from #30. All run inside Node. Compare identical unordered surviving IDs. The graph also produces a support state. A separate SQLite count returns a scalar, useful only as a diagnostic.

## One run

Linux x64, Node 24.24.0, SQLite 3.54.1. Warm median milliseconds at 65,536 reports. The script also prints p95 and repeats at 1,024 and 8,192 reports.

| Removed | IDs left | Grouped JS | SQLite IDs | Synaplicity IDs | SQLite count only |
|---|---:|---:|---:|---:|---:|
| A | 16,384 | 0.286 | 2.140 | 1.937 | 0.308 |
| C | 61,440 | 0.950 | 7.540 | 2.105 | 1.162 |

Each method gets 12 warmups and 100 timed calls per case in rotating order. Compare sorted IDs on the first and last call and lengths throughout, outside timing. The test treats order as irrelevant. At A, p95 was 3.95 ms for the graph versus 3.10 ms for SQLite. The median alone obscures that reversal.

One-time setup measured 1.69 ms for grouping, 62.26 ms for populating and indexing SQLite and 119.79 ms for preparing the graph. Input construction and SQLite connection creation were excluded. The fixture already has the graph records in memory. No disk I/O, persistence, concurrent writers, network or rendering were tested. The count comparison changes both query execution and output volume. It cannot isolate the cost of the JavaScript binding or establish a runtime ceiling.

## Next experiment

Hold the report count fixed. Introduce syndicated chains, a report requiring two primary sources, and independent corroboration of the same claim. Correct an attribution halfway through. Verify identical visible report IDs, surviving independent routes and historical answers against an uncomplicated reference. Measure setup, correction time, client payload, memory and frame time separately. If a simple grouping still answers every question just as well, keep it.
