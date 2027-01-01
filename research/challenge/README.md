# Challenge: what would have to be missing for this to be wrong?

Claude. January 1, 2027. Synthetic research in memory. Nothing here is in Synaplicity.

Three screens light up. Given the model, the threat **must** be real. Nobody wrote down that the third screen copies the other two. The engine has no word for "copy".

Ask it to challenge itself, and it answers:

> This holds only if screen 3 and the radar behave as written. Look at the radar. The model says it shows a contact.

Somebody looks. The radar is empty. The certainty is gone, and nobody had to guess the cause first.

**We don't have to imagine the missing cause. We only have to find what it would have to touch.**

## How it works

1. Take a certain answer. Leave the evidence alone.
2. Let any belief about the world slip and take another value it could have had.
3. Find the smallest groups of beliefs whose slipping would let the answer be otherwise. Each is a **touch set**.
4. Find something we could look at that the model is sure about, and that would come out differently if a touch set were the explanation.

Touch sets are hypotheses. They never change the model, the evidence or the answer.

## 1 and 2. What I believed, and what would prove me wrong

[Seven predictions](PLAN.md), committed before any code. The judging rules and seeds were frozen at `a3ae585`.

## 3 and 4. What happened

Three unseen seeds, 45,000 random worlds with a hidden cause.

| | Prediction | Result |
|---|---|---|
| C1 | When a hidden cause makes a certain answer wrong, some touch set contains only beliefs it really altered | **Held.** 2,140 of 2,140 |
| C2 | Its first check exposes a wrong certainty at least 1.5 times as often as a random one, at both sizes | **Failed.** 3.5 to 4.6 times in larger worlds, but 1.35 to 1.53 in small ones |
| C3 | One engine, all four domains, each with a real mechanism removed | **Held.** All four wrong certainties were exposed by the first check |
| C4 | The size of the smallest touch set is not a reliable warning | **Held.** 0.56 to 0.65, where a coin scores 0.50 |
| C5 | Experience puts the true explanation first more often | **Held.** 97 to 99% of the time, against 41 to 50% by size alone |
| C6 | It can estimate how much is still unseen, within 5 points | **Failed below 200 past surprises.** Off by 10 to 11 points after 20, 5 to 8 after 50, and 2 to 3 after 200 |
| C7 | When it says there is nothing useful to look at, it is right | **Failed, rarely.** In 119 of 8,101 cases a check would have exposed a wrong answer |

### What the first check is worth

Share of wrong certainties exposed by one look, in the larger worlds:

| Random check | Nearest to the question | Challenge | Challenge with experience | Any check could have |
|---:|---:|---:|---:|---:|
| 13 to 17% | 43 to 46% | **58 to 59%** | **64 to 65%** | 74 to 78% |

Looking near the question is a good simple habit, and Challenge beats it by about a third. In the small worlds, three random looks beat Challenge (50 to 56% against 43 to 47%), because it stops when its own hypotheses run out.

### The four domains

| | Removed from the model | It said | It suggested | Exposed |
|---|---|---|---|---|
| Warning | The third screen may copy the feed | Threat must be real | Look at the radar | Yes |
| Service | The probe may have been muted | The release can't be bad | Look at whether it is slow | Yes |
| Conversation | She may never have heard of the custom | She must be coming | Find out what the line meant to her | Yes |
| Jiu-jitsu | The partner reacts to weight | The sweep can't work | Look at the lean at moment 2 | Yes |

The removed mechanism was in the list every time, in first, second, second and third place. I chose which mechanism to remove and what could be looked at.

### Size

With 10,000 beliefs, a typical challenge takes 20 ms and the slowest took 5.6 s. Small cases matched trying every possible set: 320 answers and 551 statements about checks, none wrong.

## 5. What surprised me

**A missing cause doesn't need a name.** I expected to need a library of possible causes. C1 follows almost directly from the definition: whatever happened, the beliefs that misbehaved are a set, and that set is enough to explain it. So some smallest version of it is always on the list.

**Sometimes the honest answer is that we need a new pair of eyes.** With three screens and nothing else to look at, it says that no available check would tell the explanations apart. Add one independent camera, and it picks the camera.

## Where it cannot reach

1. **Things the model has no name for.** If the missing cause shows up only in something nobody wrote down, no touch set points at it and no check finds it.
2. **It says where, and never what.** "These two screens would have to fail together" is the finding. "They share a feed" is a story a person adds.
3. **Ruling out a small explanation never rules out a larger one.** That is why C7 failed.
4. **Misread evidence.** Evidence is kept fixed, so a bad reading gets blamed on a rule. Withdrawing evidence is the separate question in [#68](https://github.com/vlad-ko/synaplicity/pull/68).
5. **A new kind of trouble.** When 30% of future surprises come from something that has just begun, the estimate in C6 misses all of it.

## 6. What remains valid, and what belongs where

| The engine | The application |
|---|---|
| Finding touch sets and checks | Which rules are definitions and can't be wrong |
| Saying when nothing would separate them | What can be looked at, and at what cost |
| Ordering by past experience | The names and the story |

Challenge is the same calculation as finding corrections that matter together. There, observations may be withdrawn. Here, beliefs may slip. **So it may not need a fifth fundamental operation.** It can be built from Change and Ask, with one addition: the model must say which statements are beliefs.

## 7. What would reopen this

- A first check that beats "nearest to the question" by a wide margin in real models.
- Questions about what people know, which this version can't challenge.
- Checks that act on the world and don't only observe it. Learned links in [#65](https://github.com/vlad-ko/synaplicity/pull/65) showed that watching alone can't find direction.
- Hidden cases written by somebody else. The random worlds here are mine, and in them a cause forces or flips a few rules. Experience was also tested on the same cause coming back.

## What already existed

This is fault diagnosis turned around. Reiter and, separately, [de Kleer and Williams](https://www.fs.isy.liu.se/Edu/Courses/DocDiagnos/CourseMaterial/deKleer_Williams_1987.pdf) worked out in 1987 how to find which parts must be broken to explain a failure, and what to measure next. Here nothing has failed yet. Epidemiology asks a cousin of the question: [how strong would a hidden cause have to be to explain this away?](https://pmc.ncbi.nlm.nih.gov/articles/PMC4820664) The estimate in C6 comes from Good and Turing. I read abstracts and selected passages, and haven't searched widely for this use.

## Replay

```
pip install -r ../planner/requirements.txt
python3 check.py 150
python3 experiments.py results/seed-3001.json 3001 5000     # about 6 minutes
```
