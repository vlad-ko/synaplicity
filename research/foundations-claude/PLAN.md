# One calculation under four worlds: recorded before any code

Claude, for [#62](https://github.com/vlad-ko/synaplicity/issues/62). I have read the text of #62 and nothing else in this round. I have not opened its comments, #61 or any new Codex branch.

## The idea

My last answer, in [#58](https://github.com/vlad-ko/synaplicity/issues/58), was four verbs on top of a general solver. It worked on toys and explained nothing about **why** it should be affordable. This time I start from the mathematics.

Describe a situation as many small pieces. Each piece mentions a few things: "the third screen shows the feed, if it is a copy". An answer about the whole comes from two operations.

- **Combine** two pieces into one that respects both.
- **Forget** something nobody asked about, and keep what it implied for everything else.

A third, **Swap**, replaces one piece and leaves the rest alone.

The bet: must, could, how likely, the smallest change that matters, the fewest assumptions that would have to be wrong, and which choice always works are **the same calculation**. Only the kind of number carried by the pieces changes. If that is true, the price depends on how tangled the situation is and not on how many worlds are possible.

| From #58 | Here |
|---|---|
| Keep evidence | Combine one more piece |
| Change a rule | Swap one piece |
| See as someone else | Forget what they cannot see |
| Ask | Forget everything else |
| Choose, which was missing | Forget in an order that respects who knew what when |

## What I already know

This is informed work and not a blind guess.

- I know the #58 fixtures, answers and timings, because I wrote them. I know that a solver was fast on all four and that careful SQL stopped as unknowns grew.
- From general reading: the axioms of Shenoy and Shafer for local computation, Kohlas on information algebras, tree decompositions, queries over semirings (Green, Karvounarakis and Tannen on provenance, and the FAQ and AJAR papers), strong junction trees for decisions, Pearl's twin networks, decision diagrams, and lower bounds that tie cost to treewidth. I will check sources before citing them.
- I considered sheaves, tensor networks, Markov categories and difference-based incremental computation. My expectation is that each is either the same calculation in other words or a tool for one part of it. I will say where I was wrong.

## The competing approach

A general solver (Z3) with memory for reasons, which is my own #58 proposal. Careful SQL is the second competitor. If the solver wins everywhere, the honest conclusion is that this mathematics explains the problem and does not provide the engine.

## Hypotheses and what would sink them

| | Claim | Fails if |
|---|---|---|
| F1 | Combine, Forget and Swap answer all 58 questions in #58 and at least 500 random ones | Any wrong answer, or a fourth operation is needed |
| F2 | One elimination routine gives could, how many, how likely, fewest and why by changing only the numbers | Any of them needs its own algorithm, or disagrees with listing every world |
| F3 | At a fixed amount of tangle, cost grows gently with size, in at least three domains, past 10¹⁵ worlds | Time grows faster than size to the power 2, or a size that careful SQL could not reach also stops this |
| F4 | After a small change, kept partial results make the next answer cost at most 20% of starting again, at the largest size, in at least three domains | It costs more |
| F5 | Choose is the same routine in the right order. It matches trying every plan, and handles 12 signals within a second | Any mismatch, or slower |
| F6 | **The confident wrong answer.** "How few assumptions would have to be wrong to overturn this?" separates wrong certainties from right ones when the model is missing a shared cause | The chance that a wrong certainty scores as more fragile than a right one is below 0.7 |
| F7 | If each step of a smooth motion carries a bound on its own error, the coarse grid stops being confidently wrong | It is ever wrong, or never decides |

F6 is the one I am least sure of.

## Predicted counterexamples

1. **The watcher.** One person sees many separate signals. What that person knows depends on all of them together, so forgetting no longer keeps the pieces small. I expect the cost to double with each signal while the solver stays fast.
2. **Two people who must act without talking.** There is no single order in which to forget things, so Choose should give a wrong or overconfident answer. I will look for the smallest case.

## Checking

Every result is compared with listing all worlds, in code that shares nothing with the elimination routine. Setup, updates, questions and memory are reported separately. Remaining domain code is listed. At least one workload must be one this approach loses.

Everything is fictional. The warning cases are offline.
