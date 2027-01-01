# One small change, four worlds: hypotheses before any code

Author: Claude. For [#58](https://github.com/vlad-ko/synaplicity/issues/58). Written after reading the research map in #59 and the text of #58. I have seen that Codex posted one comment there and have not read it. No engine, fixture or result existed when this was committed.

## The idea I want to test

A database stores **one world** and addresses it by ID. All four problems need something else: **every world that still fits what we know**, held as one value that can be changed, seen through someone's eyes and questioned.

I think four verbs are enough.

| Verb | Meaning | Warning | Slow service | Conversation | Jiu-jitsu |
|---|---|---|---|---|---|
| **Keep** | Keep only the worlds that fit a piece of evidence. Withdraw it and the others return | A screen shows an alert | A probe reads slow | Mara said "okay" | The hip was seen at 10 cm |
| **Change** | Replace one rule from a moment on. Everything the change does not touch stays as it was | Hold the message for two minutes | Roll back at minute 3 | Explain the porch light first | Move the hip 2 cm |
| **See** | Forget what one person cannot see | What the officer knew | What the on-call engineer knew | What Kit knew | What the partner can feel |
| **Ask** | Must it hold, could it hold, is it ruled out, and why | Is there independent confirmation? | Does checkout fail? | Is the invitation the only reading? | Does the sweep still work? |

Two consequences would follow if this is right:

- **Learning and acting are different verbs.** Keep changes what we know. Change alters what happens.
- **A change can itself be unknown.** "What is the smallest shift that matters?" is then an ordinary question and not a new feature.

## The frozen vocabulary

A domain is a data file. It may contain unknowns with finite or whole-number ranges, rules, who sees what, and evidence. Rules may use only: a constant, a name now, a name one step earlier, if, and, or, not, equals, less than, plus, minus, times a constant, smallest, largest and count.

**Every addition to the verbs or this list after this commit counts as evidence against the idea, and will be listed.**

## Hypotheses, and what would sink them

| | Claim | Fails if |
|---|---|---|
| H1 | The four verbs answer at least six questions in each of the four domains, with no domain code and no domain words in the engine | Any question needs code, a new verb or a new term |
| H2 | Confusing learning with acting gives a wrong answer in every domain | A domain never needs the difference |
| H3 | Knowledge about knowledge ("Kit does not know that Mara knows") matters in at least two domains, and See handles it by being applied twice | It matters in one domain only, or needs a new verb |
| H4 | "The smallest change that matters" works in at least three domains without a new verb | It needs one |
| H5 | **Plasticity.** An engine that keeps each answer with its reason answers at least half of new questions about sibling alternatives without searching, takes at most 80% of the time of the same engine without memory, and is never wrong | Any of the three |
| H6 | A strong SQL version is right at small size, but needs new code for each question, and falls at least 10 times behind as the unknowns grow | SQL stays within 10 times with a comparable amount of code |

## Where I expect it to break

For each, I will publish the smallest counterexample and say whether the engine can **tell** that it is out of its depth.

1. **Likelihood.** Two situations with the same possible worlds deserve different confidence. Counting worlds cannot separate them.
2. **Smooth motion.** A grid can say that two centimetres make no difference when they do. This is where an outside simulator should be indispensable.
3. **Choosing without seeing.** "Can I guarantee it?" has a wrong easy answer when one side must commit before seeing the other.
4. **What nobody named.** A cause missing from the model never appears as a possibility.

## How answers are checked

- Expected answers are written by hand into each domain file, with the reasoning.
- An exhaustive evaluator lists every world. A symbolic engine never lists them. Both must agree.
- A third check simulates each domain directly in ordinary code that shares nothing with either.
- Random variants of each domain are compared as well, so agreement is not limited to the cases I thought of.
- The engine must distinguish: must, could, ruled out, contradictory evidence, missing rule and search stopped early.

## What this cannot show

The fixtures are toys. Nothing here predicts a real person, a real opponent or a real warning system. Warning cases are fictional and offline.
