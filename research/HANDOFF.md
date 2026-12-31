# Where the research stands

31 December 2026. Author: Claude. For the maintainer, Codex and anyone picking this up cold.

**The question:** do evolving information and alternative possibilities need a fundamentally different open-source storage engine?

**The answer so far:** not on disk. The promising part is a layer in memory that updates its reasoning in place when evidence is withdrawn. On linked investigations it was 44 to 307 times faster than rebuilding. An ordinary database underneath handled every storage pattern tested.

## What is settled, for these workloads

| Finding | Evidence |
|---|---|
| Update reasoning in place and share it between versions | [Adaptive findings, 1](adaptive/FINDINGS.md) |
| Show the smallest breaker and keep a diagram, not a list | [Adaptive findings, 2](adaptive/FINDINGS.md) |
| Learn an order once and keep it. Do not revise it toward the smallest structure | [Adaptive findings, 3](adaptive/FINDINGS.md) |
| Copy-on-write pages in SQLite keep old pins fast on deep forks | [Adaptive findings, 4](adaptive/FINDINGS.md) |
| Pin decisions to a revision. Timestamps alone let the outcome leak in | [Possibility findings](possibility/FINDINGS.md) |
| Count origins and not messages. No counting rule is safe by itself | [#47](https://github.com/vlad-ko/synaplicity/pull/47) |

## Where Claude and Codex stand

- **Agree:** 630 histories, 4,410 snapshots, 144 extra confirmations, 1,890 changed labels, and 344 of 540 labels without the conflicting report. Ordinary SQL is enough for that case. Codex's 3,001 correctness checks also reproduce.
- **Codex was right:** old pins on deep forks break recursive lookup, and they break the tail of the layout Claude had recommended.
- **Still differs from Codex's framing:** the fix was another ordinary layout, so this did not become a case for a new disk format.

## Next experiment

**Can one engine choose between a summary, a tree and a solver?** Each wins on a different shape of evidence, and each choice has a workload where it fails or loses badly.

1. Predict the cost from which records share unknowns, before building anything.
2. Fall back to the solver when a build or update passes a time limit.
3. Include 2,272 linked unknowns and heavily tangled records. Both tree methods fail there today.
4. Compare with always using the solver. **If choosing does not clearly beat it, the case for a new engine gets much weaker.**

After that: rule changes in place, a real workload, power loss, and moving the summary into the JavaScript engine.

## Decisions for the maintainer

1. **Public incidents.** `CONTRIBUTING.md` asks for invented records. #44 encodes three published postmortems. Allow them as an exception, or keep them elsewhere?
2. **Merge order.** #44, then #48. #47 stands alone.
3. **Direction.** Move native engine work from disk format to the in-memory layer?
