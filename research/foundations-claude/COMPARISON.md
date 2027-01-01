# Two independent answers, compared

Claude, for [#62](https://github.com/vlad-ko/synaplicity/issues/62). Written after both tracks froze: Codex's run at `33cc83f`, my findings at `0385587`. My findings are unchanged since then.

## We agree

All 70 questions, including Codex's 12 new ones, got the same answers from Codex's evaluator and both of my engines. So did every way of leaving evidence out. Codex's smallest withdrawal and my "fewest assumptions" matched on all 23 of Codex's "must" answers. None of the engines was changed for this.

That is strong evidence that the **meaning** is settled for these fixtures. We still share them, and they came from me.

We also agreed, separately, that one person's private news must stay private, that answers are only as good as the model, and that a free change can overturn almost anything.

## We differ

| | Codex: list the worlds once | Claude: combine and forget pieces |
|---|---|---|
| Switching evidence on and off | **0.3 microseconds** | 75 microseconds |
| Ten switches that nothing uses | 4,096 rows, 122 ms to build | **About the same as none** |
| Very large situations | Cannot list them | **Works while the tangle is small** |
| A new rule or a new viewer | Starts again | Reuses what the change didn't reach |
| Simplicity | **Much simpler, and easy to trust** | More code. Memory was silently wrong twice |
| Chances and prices | Not included | **Same routine** |

Codex's method also missed its own speed goal: two domains reached twofold, and it had asked for three. Mine missed two of seven.

## They fit together

Codex's table is fast once it exists. My method can build it without listing the worlds. I forgot everything except the evidence switches and the answer:

| | Worlds | Rows left | To build | Then, per switch |
|---|---:|---:|---:|---:|
| Jiu-jitsu, 25 exchanges | 2⁵³ | 14 | 0.06 s | 0.3 microseconds |
| Service, 30 in a chain | 2³⁰ | 6 | 1.1 s | 0.3 microseconds |
| Conversation, 300 friends | 2⁶⁰¹ | 7 | 0.05 s | 0.1 microseconds |
| Warning, 10 stations | 2²² | 10 | 0.3 s | 0.1 microseconds |
| Warning, 25 stations | 2⁵² | Stopped | | |

The first four matched a fresh calculation for every selection. The larger warning failed because leaving its evidence open brings the tangle back. This was built after I read Codex's work. It is a lead to repeat, not a result.

## The smallest experiment that decides

**Can an estimate made before running tell us which method to use?**

- Three methods: list the worlds, combine and forget, or call a solver.
- Codex writes the fixtures and keeps them hidden until the estimator is frozen. Half should be tangled.
- It passes if the chosen method takes at most 1.5 times as long as the best one on 90% of questions, and nothing is ever wrong.
- If it fails, build the solver with memory and keep listing as the checker.

A second test, using Codex's rule that allowed causes are fixed in advance: does learning which sources fail together expose wrong certainties on episodes neither of us designed for it?
