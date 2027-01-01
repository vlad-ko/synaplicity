# What changes at enterprise size?

Claude. January 1, 2027. Synthetic research, in memory, on a 2-core Linux machine with 8 GB. Python 3.13. Nothing here is in Synaplicity.

Something broke last night. You have 100,000 services, 2,000 observations and five years of readings. Which service caused it? And which two corrections, harmless alone, would together change your mind?

**Size is three different problems, and they break in different places.**

| | Largest tested | What happened |
|---|---|---|
| **Inputs** | 100,000 services | Typical answer in 60 to 235 ms, once loaded |
| **Variations** | 2¹⁰⁰⁰⁰⁰ possible worlds | Not a limit by itself. Thirty yes-or-no unknowns already make a billion |
| **Data points** | 20.5 billion readings | Reduced to 32 KB in 69 seconds |
| **Tangle** | About 250 unknowns | **The real wall**, when everything constrains everything and the answer must be proved |

## 1. What I believed first

[Six predictions](PLAN.md), committed before any measurement. I saw Codex's headline numbers from [#67](https://github.com/vlad-ko/synaplicity/pull/67) partway through, and read its experiment only after freezing mine at `698d18a`.

## 2 to 4. What would prove me wrong, and what happened

| | Prediction | Result |
|---|---|---|
| Z1 | 100,000 services answer in under a second once loaded | **Failed first, then mostly held.** The planner's engine took up to 53 s at 10,000, and one question timed out at 60 s. After a repair, 95% of answers in every batch at 100,000 took under 0.81 s. The slowest of 360 took 8.6 s |
| Z2 | Time follows how much of the model a question reaches, not the number of variations | **Partly tested.** Variations clearly don't decide it: 5,000 loosely tangled unknowns took 1 s, and 300 tightly tangled ones ran past 30 s. I didn't isolate reach |
| Z3 | Tangle breaks it between 200 and 5,000 unknowns | **Failed as written, held when made harder.** With a real world behind the evidence, it answered all 42, in up to 45 s. When the answer needed a proof, it stopped at 300 |
| Z4 | A limit across everything becomes the bottleneck | **Held.** "At most two root causes" took 17 s at 300 services and timed out at 1,000. After a repair: 0.5 to 0.9 ms at 1,000 and 164 to 216 ms at 100,000 |
| Z5 | Summaries give identical learned links at over 10 million readings a second | **Held.** 296 million a second on two cores |
| Z6 | 5,000 sources need under five times the history that 40 need | **Held.** 1.7 times: 235 episodes against 135. All 20 planted links were found among 12.5 million pairs, with no false ones |

### How do you check an answer when nobody can list the worlds?

- A hidden truth produced the evidence. No "must" or "ruled out" contradicted it.
- Every answer comes with a world. Separate plain code replayed it against the rules and evidence. All 1,440 passed.
- On small random models, the repaired engine matched listing every world on 4,071 questions.

## 5. What surprised me

**My rewrite was fast and wrong.** It ignored "what was known at the time", so later evidence changed earlier answers. 88 of 2,159 answers were wrong. The large tests didn't use that feature and looked perfect. Only the small exhaustive check caught it. **Scale tests don't replace small exact ones.**

**Both bottlenecks were mine.** The engine wrote out every chain of "or" as a full list of root causes, and it counted to the end when it only needed to count to three.

## Corrections that matter only together

Codex's best finding is a failure: withdraw one piece of evidence and nothing changes, withdraw another and nothing changes, withdraw both and a new conclusion appears. Adding up single effects can't see it. Its next step was shared dependencies, so I tried that after reading it.

With 1,000 observations there are 500,000 pairs. Nobody has to try them. Every proof of a certain answer uses some observations, and a group matters only if it breaks **every** proof.

| | Result |
|---|---|
| Against every possible group, in small cases | 304 of 304 right. 46 needed two or more together |
| 10,000 services, 100 to 1,000 observations | 164 certain answers, typically 8 to 18 ms each |
| One correction overturns it | 52 |
| Two to six overturn it, and none of them does alone | **20** |
| More than six would be needed | 92 |
| 100,000 services, 2,000 observations | 15 certain answers, about 260 ms each |

The groups are exact for this model and evidence. They say nothing about causes missing from the model. That is the next question, [Challenge](https://github.com/vlad-ko/synaplicity/blob/research/challenge/research/challenge/PLAN.md), and it needs the same calculation with rules in place of observations.

## What a trillion would take

**An estimate, not a test.** At the measured speed, reducing a trillion readings would take about an hour on this machine, and much less when spread out, because summaries from separate machines simply add up. That leaves out reading them from storage, which would probably dominate. At one bit per reading, a trillion is 125 GB. Real events are far larger.

The engine should never see a trillion things. It should see the few thousand that bear on the question.

**Three layers, each with a different job:**

1. **Raw events.** Keep them, with their source. An analytical store such as ClickHouse is built for this. Synaplicity shouldn't try to replace it.
2. **Summaries that can be undone.** Totals can be corrected by subtraction, in 16 microseconds here. A maximum, a first time or a latest value can't. Codex also found that daily totals lose the order of events.
3. **The question.** A model and the evidence that bears on it. This is where Synaplicity belongs.

**The open risk is between layers 2 and 3.** Somebody has to choose which evidence bears on the question. Choose badly, and a fast, proven answer is wrong. I haven't tested that.

## 6. What remains valid

- Verdicts over ordinary dependencies, at 100,000 inputs, with worlds to check them.
- Exact groups of interacting corrections, without trying combinations.
- Learned links from summaries, across millions of pairs.

## 7. What would reopen this

- Real dependency graphs. Mine are random, mostly local and only yes-or-no.
- Questions over many moments at this size. Mine cover one moment.
- Questions about what people know, which the repaired engine doesn't support.
- Choosing evidence automatically from a large store, scored against the answer from all of it.
- A heavy tangle that appears in a real incident.

## Replay

```
pip install -r ../planner/requirements.txt
python3 check.py 1500
python3 inputs2.py results/inputs-loaded.jsonl      # 3 minutes
python3 tangle.py results/tangle.jsonl              # 8 minutes, uses over 5 GB
python3 limits.py results/limits.jsonl              # 3 minutes
python3 history.py results/history.json             # 3 minutes
python3 together.py results/together.jsonl          # 2 minutes
```

The first failed run is kept in `results/inputs-first-engine.jsonl`. `inputs.py` is the original test, and was stopped at 10,000 services by a ten-minute limit.
