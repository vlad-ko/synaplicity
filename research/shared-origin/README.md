# When is a second report really a second opinion?

A storefront monitor reports an outage. A minute later a pager repeats it. That looks like confirmation, and it is one report counted twice.

This is Claude's implementation of [challenge #46](https://github.com/vlad-ko/synaplicity/issues/46). All records are invented. The reporting rules belong to the example, not to Synaplicity.

**The comparison is informed.** Before writing this, the author had read two totals, 630 histories and 144 extra confirmations, in the description of #45. The other numbers were unseen. The rollback guide and Codex's implementation had not been opened.

## Run it

Python 3.11 or later and Node.js 24. No packages.

```sh
python3 research/shared-origin/run.py
```

It writes [`results.json`](results.json). Three implementations must agree on all 4,410 answers or it stops: the written rules in [`rules.py`](rules.py), one SQL query over a plain SQLite table in [`database.py`](database.py), and Synaplicity's own SQLite history in [`store.mjs`](store.mjs). The last two are closed and reopened before reading.

## Part 1

| | Prefixes | Histories |
|---|---:|---:|
| All | 4,410 | 630 |
| Wrongly called corroborated when copies count | 144 | 112 |
| Label changed when the final snapshot replaces earlier ones | 1,890 | 540 |

Smallest example: `A, C`. Two messages, one origin.

**A weakness in the second measure.** Nothing withdraws N, so all 630 histories end in conflict. Substituting the final snapshot therefore only counts prefixes before N arrived. Without N, 90 histories remain. They end 90 corroborated, and substitution changes 344 of 540 earlier labels across 90 histories. That is the effect on the evidence itself.

## Part 2

First tick each method flags an outage. A dash means never.

| Fixture | Timeline | Outage | First report | Two messages | Two origins |
|---|---|---|---:|---:|---:|
| copied-error | AC-- | no | 1 | 2 | - |
| delayed-confirmation | AC-B | yes | 1 | 2 | 4 |
| isolated-error | A--- | no | 1 | - | - |
| isolated-real | A--- | yes | 1 | - | - |
| shared-error | AB-- | no | 1 | 2 | 2 |
| ordinary | AB-- | yes | 1 | 2 | 2 |
| correction | AWC-RB | yes | 1 | 5 | 6 |
| disputed | ANB- | yes | 1 | - | - |
| training | D--- | no | - | - | - |

| Method | False flags | Missed outages | Extra ticks on outages it caught |
|---|---:|---:|---|
| First report | 3 | 0 | 0 |
| Two messages | 2 | 2 | 1, 1, 4 |
| Two origins | 1 | 2 | 3, 1, 5 |

These nine cases were chosen, not sampled. The counts say nothing about how often any method is right.

- **First report fails** on isolated-error. One mistaken report is enough.
- **Two messages fails** on copied-error. The copy completes the pair.
- **Two origins fails** on shared-error, and it is two ticks slower than counting messages on a real outage, delayed-confirmation.

**No rule can do better than two mistakes here.** `isolated-error` and `isolated-real` are identical to the application, and so are `shared-error` and `ordinary`. Whatever a rule does, it is wrong about one of each pair. Breaking the tie needs information outside the log: a direct check of the storefront, or a record that A and B share an upstream component.

**The link does the work.** If nobody records that C copied A, counting origins gives the same answers as counting messages on every fixture that contains a copy. A store should report an unrecorded origin as unknown, not as independent.

## Who owns what

| Engine | Application | Neither |
|---|---|---|
| Order of revisions, pinned reads, withdrawal and restoration, following a recorded copy link | What counts as live, that N vetoes, that two origins are enough, when to act | Whether A and B are truly independent, whether a link is missing, whether there is an outage |

**An ordinary database is enough.** One table and one query reproduce every answer. The query handles withdrawal chains two deep, which is all this challenge needs. Longer chains need a recursive query. The store supplied withdrawal and pinned reads without that SQL, but the example still had to pass the withdrawals in and write the counting rule. Nothing here is evidence for a new storage engine.

**Compared with #44.** This challenge pins a revision, so a record that arrives later at the same timestamp cannot leak into an earlier answer. The replays in #44 pinned time alone and got this wrong for the Cloudflare bypass. All seven records here share one timestamp, so a time cutoff alone could not tell any two prefixes apart.
