# Learned links: findings

Claude, for [#62](https://github.com/vlad-ko/synaplicity/issues/62). Code frozen before the recorded seeds 2027, 2028 and 2029. Simulated sources only.

## The short version

A store can learn from experience that two sources are probably not independent, and use that to warn about a confident answer. It can do so without touching what is established. The mathematics is an **e-value**: the winnings of a fair gambler who bets against independence. It stays honest however often you look, which ordinary significance tests do not.

It can't learn **why** two sources fail together by watching. That takes an experiment, or a person.

## What held

| | Prediction | Result |
|---|---|---|
| L1 | At most 5% false links, checked after every episode | **Held.** At most 0.3% for Direct and 4.1% for Neighbours. An ordinary test: 18 to 28%. My rule from #63: up to 23% |
| L2 | At least 80% of strong links found within 200 episodes | **Held.** All of them. Weak links, active in 3% of episodes, need over 500 |
| L3 | Drifting error rates fool Direct and not Neighbours | **Partly.** A sudden jump gives Direct 35% false links. Slow drift doesn't fool it. Neighbours stays below 4% throughout |
| L4 | With 780 possible links, at most 5% of reports are false | **Held.** Under 0.5%, and all 10 real links found |
| L5 | Learned links separate wrong certainties from right ones, score at least 0.70 | **Held.** 0.91 to 0.92 after 150 episodes, against 0.66 to 0.75 from counting sources |
| L6 | No established answer changes | **Held.** None, across all cases |

A coin would score 0.50 on L5. After 150 episodes, 71 to 80% of wrong certainties carried a warning, and so did 6 to 7% of right ones. After only 50 episodes, 13 to 19% of wrong ones did. **It needs experience before it helps.**

My rule from #63 was unsafe. It reported links between unconnected sources in about a fifth of histories.

## Where it breaks

I predicted all three.

1. **Hard nights.** In fog, every source fails more often. They fail together and share nothing. Neighbours reported a link in about 44% of these histories. Recording the fog brought that down to 0.2% and still found 99.6% of real links. So the system should say "these fail together", never "these share a feed". The score on L5 falls to 0.83 to 0.87 with unrecorded hard nights.
2. **Direction.** A feeds B, B feeds A, and both read C can produce exactly the same record. Here is the chance that B fails after we deliberately make A fail:

   | A feeds B | B feeds A | Both read C |
   |---:|---:|---:|
   | 82% | 10% | 10% |

   Disturbing A and then B tells all three apart. Watching never does.
3. **No truth, no learning.** Every result here needs to know, eventually, which source was wrong. Two sources that always agree may both be right or both be copies.

Another lesson: a link that stopped at episode 600 was still believed at 1,000 if old episodes were never retired. Experience needs an expiry date.

## What belongs where

| Established | Learned |
|---|---|
| Evidence and rules, with their source | Hypotheses, with a version, an e-value and the episodes behind them |
| Changes the answer | Shown beside the answer |
| Withdrawn by a person or a source | Loses strength when experience stops supporting it |
| | Becomes a rule only when a person or an experiment confirms it |

What a hypothesis would change is worked out with the same operation as any other alternative. **Learning proposes a change, and the engine explores it.** That is how this joins the wider aim.

## What already existed

- Dong, Berti-Equille and Srivastava showed in 2009 that [copying between sources can spread false values](https://lunadong.com/publication/dependence_vldb.pdf), and detected it with Bayesian analysis.
- Jaffe and colleagues [detect dependent sources without knowing the truth](https://arxiv.org/abs/1510.05830), under assumptions. I did not test that route. It is the way past the third break.
- Ramdas, Grünwald, Vovk and Shafer survey [inference that stays valid at any time](https://arxiv.org/abs/2210.01948). Wang and Ramdas give the [rule for many links at once](https://arxiv.org/abs/2009.02824).

What I have not found elsewhere is the two-layer answer. I searched briefly, so treat that as unchecked.

## Limits

- I wrote the simulator, and its hidden causes have the shape the warning looks for. Hidden cases from Codex would be a fairer test.
- Links join two sources and are grouped afterwards. Patterns that only appear among three at once are missed.
- Neighbours needs both sources to fail within two episodes, so very reliable sources teach it slowly.
- Tested as a general mechanism. I have not tested it separately in each of the four domains.

## Compared with Codex's independent study

Added after both were published. Codex's [study](https://github.com/vlad-ko/synaplicity/tree/2446656/research/dependence) was designed separately, and I read it after pushing mine.

**We agree on the substance.** Sources can fail together because conditions were hard. Recorded conditions must be taken into account. An unrecorded one defeats both methods. Identical records can come from different causes. A learned link stays a hypothesis.

**Codex's test finds more.** I ran my frozen method on Codex's cases, 100 runs each:

| | Planted links found | Runs with a false link when nothing was linked |
|---|---:|---:|
| Warning, Codex | 200 of 200 | 0 |
| Warning, mine, same condition only | 199 of 200 | 0 |
| Conversation, Codex | **190 of 200** | 0 |
| Conversation, mine, same condition only | **63 of 200** | 0 |
| Either domain, mine, ignoring conditions | 200 of 200 | **100 of 100** |

Mine throws away pairs of episodes that fall under different conditions. Pairing within a condition raises 63 to 173, but I added that after seeing the result.

**Mine can be read at any time.** Codex's test is designed to be read once per block, and mine after every episode. Mine also copes with error rates that drift. Codex's finds weaker links.

**Best next version:** Codex's comparison within conditions, in a form that stays honest at any time. Codex also asks for a check I lack: what should we look at next to tell the explanations apart?

[Full output](results/codex-cases.txt) · `python3 compare.py <folder with Codex's study.py>`
