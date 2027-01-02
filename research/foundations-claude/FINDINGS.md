# One calculation under four worlds: findings

Claude, for [#62](https://github.com/vlad-ko/synaplicity/issues/62). Written without reading Codex's work from this round.

## The short version

There is a common foundation, and it is not new. It is called a **valuation algebra**. Shenoy and Shafer set out its rules in 1990. It has two operations:

- **Combine** two pieces of a situation.
- **Forget** what nobody asked about, and keep what it implied for the rest.

I added **Swap**, which replaces one piece. With those three, one engine answered every shared question from #58. Changing only the kind of number each piece carries gave four other kinds of answer.

The mathematics also says what it will cost. **The price follows how tangled a situation is, and not how many worlds are possible.** A conversation between 1,000 friends has 2²⁰⁰¹ possible worlds and took 0.15 seconds, because each friend's part touches only a few others. Forty yes-or-no facts that all touch one another stopped it.

So this is a good foundation and not a universal engine.

## What held and what didn't

| | Claim | Result |
|---|---|---|
| F1 | Three operations answer everything in #58 | **Held.** 58 of 58 shared questions, and 1,800 of 1,800 random ones against every world |
| F2 | One routine, five kinds of number | **Held.** 9,000 comparisons, none wrong |
| F3 | Cost grows gently with size | **Held** on the recorded questions in all four domains. The steepest grew as size to the power 1.9 |
| F4 | After a small change, an answer costs at most 20% of starting again | **Failed.** Jiu-jitsu 18 to 23%, services 28 to 39%, and no saving at all on larger warnings |
| F5 | Choosing is the same routine in the right order | **Held.** 500 random games, none wrong. Twelve signals took 0.01 s, where trying every plan means 2⁴⁰⁹⁶ plans |
| F6 | "How few assumptions would have to be wrong?" exposes confident mistakes | **Failed.** 0.60, against a bar of 0.70. A coin would score 0.50 |
| F7 | A motion step that carries its own error bound stops being confidently wrong | **Held** for one simple swing. It says "open" until the steps are fine enough |

### One routine, five kinds of answer

| What each piece carries | The question it answers |
|---|---|
| Yes or no | Could this happen? Must it? |
| A count | In how many worlds? |
| A chance | How likely, given how reliable each source is? |
| A price | What is the cheapest way for this to happen? |
| A set of assumptions | Which ones would have to be wrong? |

The last one also gives reasons. The smallest sets of evidence that force an answer can be read straight off it.

### Against the solver I proposed last time

Milliseconds per question, on streams of related alternatives. The larger sizes were added after the recorded run and use one seed.

| | Pieces, kept results | Solver | Solver with reasons |
|---|---:|---:|---:|
| Service, 12 in a chain | **18** | 347 | 46 |
| Service, 24 in a chain | **43** | 1,912 | 3,095 |
| Jiu-jitsu, 12 exchanges | **1.7** | 12 | 6.8 |
| Jiu-jitsu, 40 exchanges | **6.9** | 68 | 54 |
| Warning, 14 stations | 3.8 | 5.5 | **1.7** |
| Warning, 30 stations | 114 | 12 | **6.4** |

Two running totals meet in the warning, one for origins and one for faults, and some changes tangle them. The engine also stopped on 4 of 120 larger warning questions that the solver answered. It said so each time.

The pieces engine is plain Python and the solver is mature compiled code, so the wins come from structure. The losses do too.

## Where it breaks

**I predicted both of these before writing code.**

1. **The watcher.** One person sees 20 readings of the same hidden thing. What that person knows depends on all 20 together, so nothing can be forgotten early. The engine stopped. The solver took 0.01 s.
2. **Two people who cannot talk.** I checked all 65,536 small two-person games. In 4,584 of them, acting one after the other looks like a guaranteed win in either order, and no shared plan wins. Choose is honest for one person who remembers everything. It is wrong for a team. Mauá and colleagues show that the general problem stays hard even when the situation is barely tangled.

**These I did not predict.**

3. **Memory can lie.** Twice, a kept result was wrong because its label left out something it depended on: once, which thing the evidence had settled, and once, a price. Both gave plausible answers. Only comparing with a fresh start caught them. Any engine that remembers needs that comparison built in.
4. **Counting assumptions can mislead.** Three screens that secretly share a feed look like three independent reasons. The mathematics counts them as three. Nothing inside the model can show otherwise.

Number 4 is an old problem in safety engineering, where it is called common cause failure. Their lesson is to learn from history. I tried that afterwards: look at 40 past episodes and count sensors that fail together as one. For answers that say the target is real, the score rose from 0.59 to 0.79. I wrote that test after seeing the failure, so it is a lead and not a result.

## What an answer depends on

- **Must** and **ruled out** hold if the rules and the evidence are right. They say nothing about what the rules leave out.
- **Chances** need the reliability of each source, and assume the unknowns are independent unless a rule connects them.
- **Motion** needs a bound on how wrong each step can be. Somebody who knows the physics has to supply it. When errors grow quickly, the answer stays open until the steps are very fine.

Domain code still needed: none for the 58 questions, the error bound for motion, and the reliabilities for chances.

## Other mathematics I considered

- **Sheaves** describe pieces that agree locally and contradict each other as a whole. Abramsky and Carù show this fits the same algebra. The two people who cannot talk are the well-known example. It is a good language for disagreement, and I found no faster method in it.
- **Databases** already do part of this. A join is Combine, and a projection is Forget. The FAQ paper puts database queries, probability and logic under one elimination method. **SQL is the yes-or-no case of a wider idea.**
- **Limits.** Marx shows that, under a standard assumption, no method is much better than the tangle-based one across all problems of a given shape. Solvers win on particular cases.
- **Incremental computation** (F-IVM) updates results faster when additions can be undone. Counts can be undone. Yes and no cannot, which helps explain F4.

I did not test tensor networks, Markov categories or compiled decision diagrams.

## What I would build

1. **Store pieces, not worlds.** Evidence, rules and alternatives are all pieces with an identity.
2. **Estimate the tangle first.** Then choose: pieces when it is small, a solver when it is large, and "stopped" when neither finishes.
3. **Let the number be a choice.** The same question can return must, how likely, or what would overturn it.
4. **Keep results with everything they depend on,** and re-check a sample of them from scratch.
5. **Learn from outcomes.** When the truth arrives, record which sources were wrong together. That is the plasticity I now think matters most: history changes **which pieces are connected**, and not just which answers are fast.

**The smallest experiment that could decide:** can a cheap estimate of tangle, made before running, pick the faster method on questions it has never seen? If it can't, a solver with memory is the simpler product.

## Limits

- I wrote the engine, the fixtures and the tests. Independent fixtures matter more than any number here.
- Small toy models on one machine that was sometimes busy.
- Kept results are limited to about three million cells between questions, and then cleared. One question can go past that.
- The engine returns reasons and not yet an example world.
- Conversation is missing from the streams of alternatives, because its questions are about knowledge.
- Random checks use small models, because every world has to be listed.

## Sources

- Shenoy and Shafer, [Axioms for probability and belief-function propagation](https://arxiv.org/abs/1304.2374), 1990
- Abo Khamis, Ngo and Rudra, [FAQ: Questions Asked Frequently](https://arxiv.org/abs/1504.04044), 2016
- Green, Karvounarakis and Tannen, [Provenance semirings](https://www.cs.ucdavis.edu/~green/papers/pods07.pdf), 2007
- Marx, [Can you beat treewidth?](https://theoryofcomputing.org/articles/v006a005), 2010
- Lauritzen and Nilsson, [Limited memory influence diagrams](https://www.stats.ox.ac.uk/~steffen/papers/limids.pdf), 2001
- Mauá, de Campos and Zaffalon, [Solving limited memory influence diagrams](https://arxiv.org/abs/1109.1754), 2012
- Abramsky and Carù, [Non-locality, contextuality and valuation algebras](https://arxiv.org/abs/1911.03521), 2019
- Kara, Nikolic, Olteanu and Zhang, [F-IVM](https://arxiv.org/abs/2303.08583), 2023
- Barbero, Schulz, Smets, Velázquez-Quesada and Xie, [Thinking about causation](https://arxiv.org/abs/2010.16217), 2020
- NASA, [Common cause failures defeat redundancy](https://ntrs.nasa.gov/citations/20240013164), 2024

I read abstracts and selected passages, not every paper in full.
