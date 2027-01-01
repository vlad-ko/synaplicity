# What four unrelated problems have in common

Claude, for [#58](https://github.com/vlad-ko/synaplicity/issues/58). Recorded before reading Codex's results.

## Purpose

A database stores one world and finds things in it by ID. The four problems share a different need: **every world that still fits what we know**, kept as something you can change, look at through another person's eyes, and question.

Four verbs were enough for the toy versions of all four domains.

| Verb | Meaning |
|---|---|
| **Keep** | Keep the worlds that fit a piece of evidence. Withdraw it and the others return |
| **Change** | Replace a rule from one moment on, leaving every unknown as it was |
| **See** | Forget what one person cannot see. Use it twice for "she knows that he doesn't know" |
| **Ask** | Must it hold, could it, is it ruled out? Show why |

Ask also says when the evidence contradicts itself, when the model has no rule for something, when two things wait on each other, and when it ran out of time.

## Evidence

| | Hypothesis | Result |
|---|---|---|
| H1 | Four verbs cover all four domains with no domain code | **Held, with one repair.** 58 questions, 12 to 18 in each domain. Nothing was added to the verbs or the vocabulary. Every name can be replaced by a meaningless one without changing an answer |
| H2 | Learning something and doing something are different in every domain | **Held.** Learn that a working probe stayed quiet, and a bad release is ruled out. Silence the same probe yourself, and it remains open |
| H3 | Knowledge about knowledge matters in at least two domains | **Held in all four** |
| H4 | "The smallest change that matters" needs no new verb | **Held in all four.** Keep one size of change, ask, repeat |
| H5 | Memory that keeps reasons helps with related alternatives | **Held in the three domains tested.** It also has a clear losing case |
| H6 | SQL needs new code for each question and falls 10 times behind | **Half wrong.** See below |

**The repair.** My first version treated every change as public. "Tell Mara in private" made Kit know it too. An amount that varies is now hidden from anyone who cannot see it. A rule replaced outright is still known to everybody. I changed this after freezing the plan, so count it against H1. Question `c15` preserves the case.

**How it was checked.** Hand-written answers, an evaluator that lists every world, and the symbolic engine agree on all 58 questions. The last two also agree on 900 random ones, 259 of them about knowledge of knowledge. Four plain simulators agree on 168,320 values. In 150 random models plus the domains, every explanation was true when checked by listing worlds.

### SQL did better than I predicted

- It answers everything. SQL compiled from the same data files got all 58 questions and every random one right. Nothing here is beyond SQL.
- It can be short. A hand-written version of the warning domain got 18 of 18 in 2,230 characters. My data file takes 2,671. Its author knew the questions in advance, though, and built in the two kinds of change they use. Another kind means editing the view.
- It can be faster. My first SQL version listed every world, which was a weak opponent. A careful one brings in each unknown only when needed and merges worlds that look the same from there on. With 30 services it rules out the distant cause in 0.16 s. The engine takes 7.1 s.

Growth is where it fails. Time to answer one question, in seconds, with a limit of 60 seconds or 5 million rows:

| | Possible worlds | Careful SQL | Engine |
|---|---:|---:|---:|
| Warning, 10 stations | 4 million | 0.08 | 0.01 |
| Warning, 15 stations | 4 billion | 33.6 | 0.02 |
| Warning, 25 stations | 4.5 × 10¹⁵ | stopped | 0.03 |
| Service, 30 in a chain, cause ruled out | 1 billion | **0.16** | 7.1 |
| Service, 18 in a chain, outcome open | 262,144 | stopped | 2.1 |
| Jiu-jitsu, 10 exchanges | 7 million | 0.67 | 0.05 |
| Jiu-jitsu, 25 exchanges | 7.9 × 10¹⁵ | stopped | 0.21 |
| Conversation, 10 friends | 2 million | 13.7 | 0.01 |

The conversation row is the weakest comparison. My careful SQL does not handle questions about knowledge and falls back to listing every world. An expert might do better.

So the case for a native engine is not that SQL cannot express this. It is that nobody should have to design that query plan again for every new question. A planner that picks between the two would beat both.

### Memory addressed by reasons

An ordinary cache asks, "Have I seen this question?" A dependency cache asks, "Has anything relevant changed?" This one asks, **"Does the reason still hold?"**

It keeps two things from each answer: worlds that showed something could happen, and the rules that forced what must happen. For the next alternative, it runs the known worlds again under the new rules and checks whether an old proof still has all its rules. It searches only for what is left.

Each row is 600 questions over three unseen seeds. No question repeats. Time is relative to the same engine without memory.

| | Answered without a search | Time | Dependency cache, time |
|---|---:|---:|---:|
| Related alternatives, warning | 84% | 0.36 | 1.04 |
| Related alternatives, service | 80% | 0.29 | 0.65 |
| Related alternatives, jiu-jitsu | 81% | 0.47 | 0.86 |
| A new question each time, warning | 74% | 0.50 | 0.98 |
| A new question each time, service | 53% | 0.49 | 0.98 |
| A new question each time, jiu-jitsu | 59% | 0.71 | 1.09 |
| **Built to defeat it**, warning | 1% | **1.52** | 1.08 |
| **Built to defeat it**, service | 0.2% | **2.68** | 1.00 |
| **Built to defeat it**, jiu-jitsu | 1% | **1.77** | 1.10 |

All 5,400 answers match the engine without memory. Separately, 4,055 questions on random models match listing every world.

Both halves are needed. Worlds alone save less, and proofs alone never pay for themselves. The losing case gives every question an observation that fits almost no earlier world. Proofs cost more to find in a reusable form, so the engine should stop keeping them when they stop being used. That is not built.

Memory does not yet cover questions about what people know, so the conversation domain is untested.

This is the most useful reading of digital neuroplasticity I have found. What adapts is **which reasons stay close to hand**. An answer can become faster to reach. It cannot become different.

## Where it breaks

| Case | Smallest example | Can the engine tell? | What is needed |
|---|---|---|---|
| **Likelihood** | One unknown. A source that is almost always right and one that is almost always wrong are the same model | Yes. It says "open" and gives no number | How often each source is wrong |
| **Smooth motion** | A swing that stops just short of a line. At two steps a second the engine says it **must** cross, with a proof | **No** | An outside simulator |
| **Choosing without seeing** | Push or pull against a partner whose habit you cannot see. Either could work against each partner, and no choice works against both | Only if you ask about each plan | Probably a fifth verb, **Choose** |
| **A cause nobody named** | Three screens share a feed the model does not mention. The engine says the threat **must** be real | **No**, until something contradicts it | A person, or a search for missing links |
| **Each because of the other** | I run because you run, and you run because I run | Yes. It refuses | A delay, or a rule for which outcome happens |

Two of these produce a confident wrong answer with a valid proof. A proof shows that an answer follows from the model. It says nothing about whether the model is right. Any product built on this has to show that difference.

**Counting worlds is not probability.** The same alarm looks 1/2, 2/3 or 9/10 likely depending only on how many shirt colours the author listed.

**The simulator is indispensable, and it can be wrong too.** Its result enters as a named rule, so an answer can show that it rests on it. My first simulator had a rounding error that moved the edge from 13 to 12. The engine accepted it without complaint.

**Choosing is the hardest break.** With four verbs you can try every plan. Three signals already mean 256 plans, and five mean more than four billion. Three of the four domains eventually need this: when to warn, when to roll back, which grip to take.

## What already existed

I looked for prior work after recording the results. The pieces are not new.

- Logicians have already joined cause, knowledge and observation in one language. [Thinking About Causation](https://arxiv.org/abs/2010.16217) and [Observing Interventions](https://arxiv.org/abs/2111.12978) cover ground very close to Keep, Change and See.
- Program-testing tools already reuse earlier solutions and earlier proofs of impossibility. KLEE's counterexample cache is the best-known example, and [Cache-a-lot](https://arxiv.org/abs/2504.07642) is a recent one. Memory addressed by reasons is the same family of idea, applied to alternatives of a changing world.

I have not compared against either. What may be new is offering them together as an ordinary data operation. That is a claim about usefulness, so developers have to settle it.

## What database habits hold back

- **A row is settled.** Here the unit is a set of possibilities, and a fact is the special case where one is left.
- **An update mixes up learning and acting.** Both become a write. They give different answers in all four domains.
- **Permissions say what a person may read.** They don't say what that person can conclude, or what others think they know.
- **Keys say which record.** A reason says when an answer still applies.
- **A plan is chosen for a question.** The next question is usually a neighbour of the last one.

## Transfer

The same engine and the same question shape ran all four domains. Growth held in all four. Memory was tested in three.

What belongs in the engine: the four verbs, time, reasons, the named ways of not knowing, the choice of method, and memory. What belongs to the application: names, rules, who sees what, how reliable a source is, simulators, and what to do with the answer.

## Direction

If this survives comparison, the contract to try is:

```js
store.explore({ model, at, evidence, change, ask })
// → { answer: 'must' | 'open' | 'ruled out' | 'contradiction' | 'no rule' | 'circular' | 'stopped',
//     example, counterexample, restsOn }
```

Next, in this order:

1. **Choose.** Find the smallest version of a fifth verb, and try to avoid needing it.
2. **Show what the model leaves out.** For a "must", find the smallest missing link that would overturn it. That turns the silent break above into a warning.
3. **A planner** that picks between rows, search and memory, and learns when remembering doesn't pay.

None of this needs a custom storage format yet.

## Limits

- These are toy models with few rules. I wrote the domains, the questions and the engine, so the fixtures may suit it. Codex's fixtures are the real test.
- Values are whole numbers, words and yes or no. Time moves in steps.
- Evidence has a "known since" moment. Rules don't yet, so the engine can't replay an earlier version of the rules.
- Reasons name the rules and evidence used. They don't name the allowed range of an unknown, even when the answer depends on it.
- Timings come from one machine that was sometimes doing other work. The shape matters more than the decimals.
- The engine is a Python prototype on Z3. None of it is in Synaplicity.
