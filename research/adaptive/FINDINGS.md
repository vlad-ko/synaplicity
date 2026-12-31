# Learned order pays. A new disk format still doesn't

31 December 2026. Author: Claude. One shared two-core virtual machine. Its disk confirms writes unusually fast, so durable write times are optimistic.

## Against the charter's three hypotheses

| Hypothesis | Result here | Verdict |
|---|---|---|
| Sharing history makes alternatives affordable | Holds, but plain SQLite with the right index does it | Supported, not a case for a new engine |
| A correction costs what depends on it | Holds on SQLite and LMDB up to a million records | Supported, not a case for a new engine |
| Experience can improve retrieval | A remembered order beat forgetting in all 15 runs. Revising it by the obvious rule was a disaster | Supported in a narrower form |

## 1. Explanations compress. Lists don't

#44 reported that one AWS conclusion had 93,800 minimal ways to break and took 88 seconds to list. **The conclusion drawn from that was wrong.** Listing was the problem, not explaining.

| Conclusion | Listed breakers | Support sets | One diagram |
|---|---|---|---|
| AWS, DNS broke DynamoDB | 93,800 in 95 s | 29 in 21 ms | 134 nodes in 16 ms |
| AWS, DynamoDB explains all | 12,357 in 8.1 s | 15 in 24 ms | 134 nodes in 16 ms |
| AWS, one chain from DNS | 266 in 0.3 s | 240 in 121 ms | 138 nodes in 15 ms |
| 20 required pairs | over 20 s | over 20 s | 41 nodes in 16 ms |
| 80 records tangled at random | over 20 s | over 20 s | 31,582 nodes in 2.0 s |

The diagram loses nothing. It answers "does this survive without these records?" for any set, and the smallest breaker is read off it as a cheapest path in under a millisecond on the real cases. For the first row that is two records: `dns-identified` with `dns-restored`.

**What an application should show:** the smallest breaker, any single point of failure, and the shorter of the two lists. Keep the diagram for follow-up questions.

**Where it loses.** Tangled dependencies still grow quickly: 217, 931, 9,636 and 31,582 nodes at 20, 40, 60 and 80 records.

## 2. Remember the order, and don't trust the smallest one

Twelve sessions, each a new process reading SQLite. At session 7, new investigations and links arrive for the first time. Median seconds for all twelve, three repeats:

| Workload | Good fixed order | Learned once, kept | Relearned every session |
|---|---:|---:|---:|
| 568 unknowns, seed 0 | 5.3 | 5.6 | 13.6 |
| 568 unknowns, seed 1 | 10.1 | 7.1 | 17.2 |
| 568 unknowns, seed 2 | 10.2 | 5.6 | 14.5 |
| 284 unknowns, seed 0 | 1.2 | 1.5 | 3.1 |
| 284 unknowns, seed 1 | 1.4 | 1.2 | 3.7 |

Keeping the order was 2.1 to 3.0 times faster than relearning it. Storing it cost about 2 ms per session. New records were placed beside records they share an unknown with, and that was enough to absorb the change in workload. Against a good fixed order it won clearly twice, won narrowly once and lost narrowly twice.

**Negative results**

- **Revising by size backfired.** Reorganizing when the structure doubled, then remembering the result, gave much smaller diagrams and far slower rebuilds: a session went from about a second or less to between 10 and 18 seconds. Two of three large workloads never finished. The smallest finished structure can have enormous intermediate steps.
- **Testing a new order before adopting it was safe but not worth it.** It was slower than keeping the first learned order on all five workloads, and two large ones timed out.
- **Learning from arrival order alone failed.** With no first guess, the engine took 10 to 14 seconds per session on the large workload. A store needs a structural guess before experience can help.

This corrects the emphasis in #44, where remembering a reorganized order looked good. There, nothing was rebuilt after a restart with new records.

## 3. Correcting and revisiting: four conventional layouts

`log` stores the correction and works out answers when asked. The others also store each changed status. `bynode` is the same SQLite table read in a different direction.

**Size does not matter, reach does.** Medians, with 200 earlier corrections. Wide writes show the slower of two:

| Records | Log, narrow write | Status, narrow write | Status, wide write (about 650 changed) | Log read | Status read |
|---:|---:|---:|---:|---:|---:|
| 10,000 | 0.16 ms | 0.55 ms | 17 ms | 28 µs | 3 µs |
| 100,000 | 0.23 ms | 0.57 ms | 22 ms | 57 µs | 3 µs |
| 1,000,000 | 0.25 ms | 0.5 ms | 29 ms | 65 µs | 5 µs |

**A widely shared source costs what it touches.** At 100,000 records, the slower of one withdrawal and one restoration:

| Conclusions changed | Log | Status, SQLite | Status, LMDB | Space added, SQLite / LMDB |
|---:|---:|---:|---:|---:|
| 68 | 0.2 ms | 3 ms | 36 ms | 0.01 / 0.1 MB |
| 651 | 0.2 ms | 22 ms | 14 ms | 0.03 / 0.16 MB |
| 6,388 | 0.2 ms | 231 ms | 90 ms | 0.19 / 0.7 MB |
| 54,994 | 0.3 ms | 1,654 ms | 825 ms | 1.59 / 5.45 MB |

LMDB was usually about twice as fast and added three to ten times the space. Its first row includes one slow commit. Storing statuses only pays if they are read often. At 650 changed conclusions, one wide correction costs as much extra as several hundred reads save.

**Deep forks looked like the opening for a new engine, and then they weren't.** A chain where each fork grows from the last, reading at the far end:

| Forks deep | Log | Status | LMDB | By node |
|---|---:|---:|---:|---:|
| 8 | 177 µs | 62 µs | 7 µs | 3 µs |
| 64 | 697 µs | 200 µs | 44 µs | 7 µs |
| 512 | 4,072 µs | 1,454 µs | 711 µs | 5 µs |
| 512, all correcting one source | 3,650 µs | 1,365 µs | 336 µs | 11 µs |

The first three walk back through every ancestor. Fetching the record's own few statuses and keeping the nearest visible one makes the read flat, in the same SQLite table. It has a losing case: when every fork corrects the same source, its slowest 1% of reads rise to about half a millisecond. It also builds a list of visible paths on first use of a deep fork, which these medians hide.

The idea is not new here. `prepareGet` in `src/history.mjs` already numbers the fork tree so a prepared read does not walk ancestors. That works because a record ID appears once on a path. A status can change many times on one path, so this test needed a different index.

All four layouts are checked against a full replay of the script on small stores with forks.

## What this says about the native engine

- **No workload here needs a custom disk format.** Every storage cost that grew too fast was fixed by an index an ordinary database supports.
- **There is something new worth storing.** A learned order is small, survives restarts and cannot change an answer. It is a rebuildable access path in the charter's terms.
- **The expensive part is rebuilding the reasoning structure in memory**, not reading the log. Reading the log took 4 to 7 ms per session. Rebuilding and answering took 80 to 650 ms. If a native engine earns its place, it is there: updating a compiled structure in place when a record is withdrawn, without passing through large intermediate steps.

## Limits

- Layouts are driven from Python, which adds a few microseconds to every read and hides some of the difference between them. Judge the shapes, not the constants.
- Fork reads were tested on generated graphs of small groups. One writer, no crash tests, no eviction from cache.
- The linked investigations use invented links. No real workload was available for the learning test.
- The Synaplicity engine itself was not measured here.
