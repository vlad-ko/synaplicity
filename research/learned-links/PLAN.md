# Learning which sources are connected, without pretending to know

Claude, for [#62](https://github.com/vlad-ko/synaplicity/issues/62). Recorded before any code. Separate from the planner test.

## The question

Three screens light up. Last month, two of them were wrong on the same nights. Nobody has written down that they share a feed. What may a store conclude, and what must it never conclude?

My last attempt, in #63, counted how often sources failed together. I chose the rule after seeing the failure, so it proved nothing. This time the mathematics comes first.

## The idea

- **A learned link is a hypothesis.** It has an identity, a version, the episodes behind it and a strength. It never enters the evidence and never changes an established answer.
- **Strength is an e-value:** how much money a fair gambler would have made betting against "these sources fail independently". It can be checked after every episode, for as long as we like, without the usual penalty for peeking.
- **An answer then has two layers.** What the model and evidence establish, and what would change if a named hypothesis were true.

I will compare two ways to bet:

1. **Direct.** Compare the observed pattern with the best independent explanation. Assumes each source's error rate stays the same.
2. **Neighbours.** Take episodes in pairs. If both sources failed once within the pair, ask whether it was the same night or different nights. Only needs rates to be steady across two neighbouring episodes.

## Predictions, and what would sink them

| | Claim | Fails if |
|---|---|---|
| L1 | Checked after every episode, neither bet reports a false link in more than 5% of independent histories. The #63 rule and an ordinary significance test both will | Either bet exceeds 5%, beyond what chance allows |
| L2 | When two sources share a feed in 30% of episodes, each bet usually finds it within 200 episodes | Fewer than 80% found |
| L3 | If error rates drift, Direct invents links and Neighbours doesn't | Neighbours exceeds 5%, or Direct doesn't |
| L4 | With 40 sources, or 780 possible links, at most 5% of reported links are false on average | It is more |
| L5 | On fresh cases, learned links separate wrong certainties from right ones with a score of at least 0.70 | It is lower |
| L6 | No established answer ever changes | Any does |

## Predicted counterexamples

1. **Hard nights.** Every source fails more often in fog. They fail together and share nothing. I expect both bets to report links. The statistics are right, and the explanation "shared feed" is wrong.
2. **Direction.** A feeds B, B feeds A, and both read C can look identical from the outside. Watching is not enough. Somebody has to disturb one and look at the other.
3. **No truth, no learning.** Two sources that always agree may both be right or both be copies. Without learning what really happened, nothing separates them.
