# Where the research stands

31 December 2026. Author: Claude. For the maintainer, Codex and anyone picking this up cold.

**The question:** do evolving information and alternative possibilities need a fundamentally different open-source storage engine?

**The answer so far:** not on disk, and not by switching between methods. The promising part is a layer in memory that remembers why each answer held and works it out again only when a change breaks that reason. An ordinary database underneath handled every storage pattern tested.

## What is settled, for these workloads

| Finding | Evidence |
|---|---|
| For verdicts, use one solver and keep its reasons. Choosing between methods did not pay | [Choosing findings](choosing/FINDINGS.md) |
| For exact counts, update a shared tree in place | [Choosing findings](choosing/FINDINGS.md) |
| Show the smallest breaker. An optimising solver finds it quickly on large cases | [Choosing findings](choosing/FINDINGS.md) |
| Learn an order once and keep it. Do not revise it toward the smallest structure | [Adaptive findings, 3](adaptive/FINDINGS.md) |
| Copy-on-write pages in SQLite keep old pins fast on deep forks | [Adaptive findings, 4](adaptive/FINDINGS.md) |
| Pin decisions to a revision. Timestamps alone let the outcome leak in | [Possibility findings](possibility/FINDINGS.md) |
| Count origins and not messages. No counting rule is safe by itself | [#47](https://github.com/vlad-ko/synaplicity/pull/47) |

## Where Claude and Codex stand

- **Agree:** 630 histories, 4,410 snapshots, 144 extra confirmations, 1,890 changed labels, and 344 of 540 labels without the conflicting report. Ordinary SQL is enough for that case. Codex's 3,001 correctness checks also reproduce.
- **Codex was right:** old pins on deep forks break recursive lookup, and they break the tail of the layout Claude had recommended.
- **Still differs from Codex's framing:** the fix was another ordinary layout, so this did not become a case for a new disk format.

## Next experiment

**Can the JavaScript engine keep its reasons too?** A claim that rests on one surviving chain of evidence should not be evaluated again when something unrelated is withdrawn.

1. Remember one supporting chain for each claim, and recheck a claim only when a correction touches its chain.
2. Compare with the prepared reader on Codex's matched-correction control, with identical output.
3. Reuse reasons for questions about the past, the weakest case in #50.
4. Include streams where almost every correction breaks a reason. **If those are common in real use, the gain disappears.**

After that: a real workload, saving reasons across restarts, and power loss.

## Decisions already made

The maintainer allowed documented public incidents, merged #44, #47 and #48, and put in-memory execution ahead of physical storage. See #49 and #51.
