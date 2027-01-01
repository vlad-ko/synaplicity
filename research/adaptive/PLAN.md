# Can a store remember where to look?

A release can hide a slow service. An investigator repeatedly sets releases aside across different revisions. Can the store learn which evidence to keep nearby, including evidence behind rules that currently fail?

## Decision before measuring

Test a bounded cache that protects repeated accesses from one-off scans. Compare it with ordinary least recently used eviction (LRU), a fixed selection from a training prefix, and direct indexed SQLite. Cache immutable dependency lists only. Recompute every verdict. Use 128 lists for 4,096 releases with 32 groups per release. Charge training and misses. Track metadata separately.

Run stable demand, moving demand, repeated scans between bursts and uniform demand. Use three seeds, 6,000 timed requests per stream, including historical and sibling reads. Check every answer against a separate reconstruction from original counts. Drop the cache, reopen and replay. A mismatch disqualifies the method.

Advance beyond research only if protected caching reduces median total time across seeds by at least 20% versus LRU on two or more streams, beats indexed SQL on those streams and adds no more than 10% to median total time on any other stream versus LRU. Report p95 and peak process memory. These thresholds guide the next experiment. They make no production guarantee.

This isolates retrieval under a fixed topology. New links must get a new identity or invalidate affected lists. No cached entry may decide what is true.
