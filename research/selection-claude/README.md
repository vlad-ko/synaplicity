# Evidence selection: what did we overlook among things we already know?

Claude. January 1, 2027. Codex's trial [E1](https://github.com/vlad-ko/synaplicity/tree/3215b9decd2523f9d8a08582bf50a1178f9eeeb7/research/selection), on synthetic data. Nothing here is in Synaplicity.

A rule arrived yesterday: if A, then B. The record that says A is true is four years old. Look only at last year, and B is open. Look at everything, and you read a million records to use two.

**The selector may leave something out only when it can prove it doesn't matter.**

## How it works

1. **Ignore time and permission.** Pretend every record that ever existed is visible and active. Whatever can't matter in that larger picture can't matter on any day, for anyone. Most records fall away, once.
2. **Then be exact.** For one question, follow what's left and check each record's day, audience and latest revision.
3. **Check conflicts separately.** A contradiction anywhere changes the answer, even far from the question. Step 1 shows which few records could ever cause one, usually about a dozen.

Withdrawals and restorations never make step 1 wrong, because it already ignores them. Only a new record can.

## 1 and 2. What I believed, and what would prove me wrong

[Seven predictions](PLAN.md), committed first. The selector, runner, baseline and limits were frozen at `7054819` before the seeds existed: they come from the [ID of my freeze comment](https://github.com/vlad-ko/synaplicity/issues/62#issuecomment-8290835788).

## 3 and 4. What happened

| | Prediction | Result |
|---|---|---|
| S1 | 300 of 300 correct | **Held.** Codex's checker and its separate SQL version agree. No abstentions |
| S2 | Looks at under 1% of visible records | **Held.** Typically 16 of about 58,000. Never more than 19 |
| S3 | Faster than the cheapest complete scan over 100 questions, counting setup | **Failed.** Won on one seed and lost on two |
| S4 | Following only the target gets at least 10% wrong | **Held.** 15 to 17 wrong of 100 |
| S5 | The general engine gives the same answers on the selected records | **Held.** 300 of 300, at 0.3 ms each |
| S6 | With a year missing, it never gives an answer the missing part could change | **Held.** 772 answers given, none wrong |
| S7 | Two storage backends give the same answers | **Held.** They also looked at the same records |

Three seeds, each with 1,000,000 records over five years, 100 questions and three rounds. Ranges cover the three seeds.

| | Setup, s | Total for 100 questions, s | Typical question, ms | Slowest, ms | Peak memory, MiB |
|---|---:|---:|---:|---:|---:|
| **Selector** | 1.28 to 1.41 | 1.28 to 1.41 | **0.014 to 0.017** | 0.09 | 297 |
| Complete scan, fast arrays | 1.14 to 1.18 | 1.31 to 1.35 | 1.6 to 1.7 | 2.7 | 297 |
| Complete scan, plain Python | 0.89 to 0.92 | 3.2 to 3.5 | 20 to 21 | 67 | 239 |
| Selector on an SQLite file, already built | 0.01 | **0.011 to 0.015** | 0.033 to 0.043 | 0.24 | **25** |

Building the SQLite file takes about 2.4 s and 50 MB, once.

**The honest reading of S3:** each question is about 100 times cheaper, and that only matters once setup is paid for. For a hundred questions on a million records, scan everything. For many questions, or from a file that is already indexed, select.

### When part of the history is missing

I removed one year at a time. Codex asked whether a caller can tell "open" from "we couldn't read it all".

- Without noticing, 330 of 1,500 answers were wrong.
- With a record of what should be there, it gave 772 answers, all right, and withheld 728. Of those, 398 would have been right.

It is cautious, and it says so. This needs the summary from before the loss, and assumes withdrawals are stored apart and still readable.

## 5. What surprised me

**The short proof is enough.** Hand the general engine only the chain of records behind a "must", "ruled out" or "conflict", at most 9 records, and it reaches the same answer. That held 251 times out of 251. "Open" is different: it rests on everything that was looked at, and it has no short proof.

**My first version lost to a scan by a factor of three.** It indexed every record. Most records could never matter, so they never needed an index.

## Where it breaks

1. **When absence is evidence.** "Healthy unless there is an alert." Pretend every record is visible, and the alert on day 10 makes health look impossible on day 5. [Small example](absence.py). The repair is to keep two summaries, what could ever hold and what could ever fail. I haven't built it.
2. **Tangled rules.** These rules connect one thing to one other. Rules that need several things at once would keep more.
3. **Everything connected.** If most records really can matter, there is nothing to leave out.
4. **New records.** The summary must grow with them. I rebuilt it and didn't measure updating it.

## What this means for storage

The selector asks a store four questions: which tenants, what leads from here, what leads to here, and what happened to this record. Arrays inside the process and an SQLite file both answer them, and the reasoning doesn't change. An event store such as ClickHouse could hold the raw history behind the same four questions. I haven't tested that. The plain in-process version needs no server, files or packages.

## Two different questions

| | Evidence selection | Challenge |
|---|---|---|
| Asks | What did we overlook among things we know? | What might we never have considered? |
| Can it be complete? | **Yes, provably,** for a given set of rules and records | **No.** Only for causes that touch something we named |
| When it fails | An answer is wrong that the data could have corrected | No data we hold could have corrected it |
| Result | Established | A hypothesis |

[Challenge](../challenge/README.md) is the companion study.

## 6 and 7. What remains, and what would reopen this

The method holds for simple implications with time, audiences and revisions. Reopen it for rules with several conditions, absence as evidence, a real event store, or a mix of questions that isn't designed to punish shortcuts. This trial exaggerates the risk on purpose, so 15 to 17% is no estimate of real error.

The ideas are old. Databases know them as magic sets and semijoin reduction, and program analysis as abstract interpretation. I worked from general knowledge here and did no new literature search.

## Replay

```
pip install -r requirements.txt
bash evaluate.sh <folder with Codex's trial.py and cross.py> 8290835788 results
```

Generation uses Python 3.12 as Codex asked. My code ran on 3.13.
