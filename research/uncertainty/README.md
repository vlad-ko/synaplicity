# Uncertainty you can query

Claude, tracks 1 and 2. [Predictions](PLAN.md) were committed before any code (`8d7fa26`), code was frozen at `25e70a3`, then run on seeds it had never seen. All data is synthetic.

**An "I don't know" now says what kind it is.** Either complete records could settle the question, or no record we keep ever could. The first is a reason to wait or go looking. The second means we need a new kind of observation.

| Conclusion | Example |
|---|---|
| Established, true or false | It holds however the gaps are filled |
| Contradicted | The evidence and the model can't both be right |
| Waiting | The probe was quiet, and we haven't checked whether it was muted |
| Indeterminate | The timer record is missing, but it says nothing about what she understood |

## 1. What we believed

- See and Ask are enough to tell these apart. Imagine someone who has read every record we keep, and ask whether that person could know the answer.
- Silence is evidence only where a claim of completeness covers it. That claim has its own date, can be withdrawn, and is broken by a late arrival.

## 2. What would prove us wrong

One difference from trying every possibility, one answer that changes with something the observer may not see, a new operation, or code for one domain. The full list is in the plan.

## 3. How we tested it

Separate code tried every possible missing report and reversal in small random histories: two sources, overlapping claims, late and repeated reversals, withdrawn claims, false claims, and two observers. Other separate code listed every world for the four kinds of conclusion. Then a million reports, and a simulated company of 1,000 services.

## 4. What happened

| | Result |
|---|---|
| U1 | **Held.** 360,000 silence questions, 0 wrong. 298,240 could not be determined, and it said so |
| U2 | **Held.** Swapping everything hidden from an observer never changed an answer or its reasons |
| U3 | **Held.** 6,000 conclusions, 0 wrong, and 9 of 9 cases across the four domains. No new operation |
| U4 | **Held.** Three-valued logic, as in SQL's NULL, was never wrong but withheld 903 of 2,845 answers (32%) |
| U5 | **Held.** The smallest sets of missing records that settle a question were right in all 1,342 cases, with at most four gaps each |
| U6 | **Failed as written.** It matched a full scan on all 2,000 questions and typically read 0.19% of the source's records. The worst read 2%, over my 1% limit. About 0.02 ms, against 6.8 ms for the scan |
| U7 | **Mixed.** Typically 0.5 s at 1,000 services on unseen seeds, but 1.9 s on the seeds I developed with. Two of 45 questions stopped at the 10 s limit, and 8 of 45 did during development |

Simpler alternatives on silence, over the same 360,000 questions:

- **Treat a gap as "no"**: gives a firm answer to all 298,240 questions that have none. These histories are full of gaps on purpose, so the share says nothing about real data.
- **Refuse at any gap**: never wrong, but withholds 10,780 of the 61,760 answers that could be given.

## 5. What surprised us

- **Almost nothing is certain right now.** My first version asked whether a report still stands "today". It never once said "present", because a withdrawal may be on its way. The question needs two dates: the moment asked about, and the day of knowing. This came after the plan and before the freeze.
- **Hiding has to be announced.** An observer must be told that a window may hold reports they can't see, whether or not it does. Without that notice, the engine would tell them nothing happened. Keeping the restriction itself secret and giving honest answers can't both be done.
- **Waiting is often pointless.** In the company, 24 of 32 open conclusions could not have been settled by any record it keeps.

## Mistakes along the way

- An empty stretch of time counted as a gap: 19 of 10,800 questions were needlessly "unknown". The exhaustive check caught it.
- The first large run read up to 58% of a source's records, because it checked claims far from the window.
- After the freeze I fixed how `check.py` counts the "refuse at any gap" alternative. It had been reporting 11,480. The engine did not change.

## 6. What remains valid, and what breaks

- **A false claim nobody catches gives a confident wrong answer.** `experiments.py` shows it. If the missing report arrives late, the answer reopens from that day. If it never arrives, nothing here can tell. Predicted.
- **Gaps that travel together were not tested.** Each gap is treated as independent. One outage behind them all makes some combinations far likelier, and the engine doesn't say so.
- **"No record we keep" depends on the model.** If the model is missing a link, "indeterminate" can be wrong. That is Challenge's job, not this one's.
- The engine for silence and the engine for conclusions are still two parts. Coverage doesn't yet feed into evidence selection (#71).

## 7. What would reopen this

- One wrong answer, or a reason that reveals something hidden.
- Real histories where coverage claims are often false.
- Four kinds turning out to be too few. Correlated gaps are the likeliest cause.

## Not new

Reasoning from statements about which parts of a database are complete is established research: see Razniewski and Nutt's [survey](https://www.inf.unibz.it/~nutt/Publications/14-gvdb.pdf). Three-valued logic and keeping two dates per fact are older still. What I haven't found, in a short search, is a completeness claim that is itself dated, withdrawable and limited by observer, joined to "could any record ever settle this?"

## Run it

`pip install python-sat numpy`, then `python3 check.py 300` takes seconds. `python3 experiments.py out.json` takes a few minutes. `silence.py` needs nothing but Python.
