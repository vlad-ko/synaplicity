# What can we conclude from silence?

January 1, 2027 · Independent synthetic tests of [Challenge #70](https://github.com/vlad-ko/synaplicity/pull/70) and a follow-up to [selection #71](https://github.com/vlad-ko/synaplicity/pull/71). [Frozen plan](PLAN.md) · [Recorded Challenge outputs](paired.jsonl) · [Absence results](absence.json)

A quiet monitor could mean that nothing was recorded, the data is missing, or the monitor itself failed. Each requires a different answer. In a conversation, an empty transcript can establish that no reply was recorded within a covered interval. It cannot establish that the person agreed.

## P1–P3 · What can a check reveal?

The implementation was already public when these independent fixtures were created. We ran the frozen code on cases its author had not supplied. This tests transfer to a deliberately adversarial family. It is not a prevalence estimate.

Two through five screens report the same value. Each is supposed to repeat a separate intermediate probe, which in turn reports the target. We fix the screens as evidence and challenge the target. For the opposite value to be possible, either the probe or its screen must deviate on every path. With two paths the four minimal explanations are both probes, both screens, or either mixed pair. Minimal means no proper subset suffices.

| Test | Result | Limit |
|---|---|---|
| P1 · Does the list match enumeration? | All 360 sets and their predicted flips agreed across 24 groups. | Two polarities, four sizes and three label permutations. A budget of one fewer slip returned an empty list even when larger explanations existed. |
| P2 · Can the first check beat chance? | It exposed 24 of 84 planted variants, exactly the expected uniform score. | Within each group only one probe disagrees, and we vary which one while keeping the recorded inputs identical. No method choosing one of those probes from that information can do better across the balanced group. |
| P3 · Can an additional fault expose a mistake? | In 24 of 24 groups the only offered check was omitted, even though the planted failure changed its reading. | A separate audit channel normally follows a fixed reference. Every minimal explanation preserves it. A larger disturbance also changes that channel. |

P3 is a counterexample to a broad reading of `nothing_to_look_at`. The implementation correctly describes its minimal explanations. A [post-run enumeration](witness.py) checked that every group also admits a larger explanation with an unexpected audit value. That observation would flag model failure. It cannot by itself identify the cause or establish the opposite verdict.

**Proposed contract.** Expose Challenge as one public request so every client receives the same limits on what was searched. Include the pinned answer, evidence scope, editable beliefs, protected definitions, allowed checks, size and time budgets, whether enumeration finished within bounds and which checks are guaranteed or merely possible to differ. Keep proposed changes separate from saved facts. Say “no separating check among the returned explanations” when appropriate. A more expensive optional pass can search for an opposite world with a changed check under a larger explicit budget. Permitting arbitrary sensor failures can make every check look useful, so require a stated fault model.

The small finite cases can be implemented by enumerating changes to eligible rules and asking the resulting questions. They justify a shared interface. They do not establish that a fifth mathematical primitive is necessary. Revisit if a new case requires information that these operations cannot express, such as checks that alter the observer's future choices.

## A1 · What does no alert mean?

Three partitions each have a report flag and a separate withdrawal flag. Each flag is true, false or unavailable at the requested disclosure cutoff. Assume stable report identities, no cross-partition cancellation and an agreed event window. A false flag means the relevant slot is covered and empty. A gap means either value is possible.

[The selector](absence.py) uses a known active alert as a witness for presence. Absence requires every slot to be definitely empty or definitely withdrawn. Otherwise retrieval is incomplete. Across all 729 input patterns it matched exhaustive completion. There were 217 present, 125 absent and 387 incomplete. Filling every gap with false made 218 unjustified absence claims and 169 unjustified presence claims. A blanket refusal on gaps withheld 278 decidable answers. These are counts over a finite grid, not rates in the field.

Smallest examples include a missing report with a known clear withdrawal channel, and a recorded alert with a missing withdrawal channel. A third case, an empty covered report slot, stays empty regardless of a missing withdrawal. A late report followed by a withdrawal gave incomplete, present, absent and then incomplete on replay of the first cutoff.

Keep coverage separate from the logical verdict. A known active witness can settle existence under partial coverage. A complete record of silence can still leave the underlying condition unknown. Test overlapping windows, late reversals, source downtime, information hidden by policy and correlated gaps next. No claim here about the deployed engine or arbitrary negation.

## Reproduce

Use a separate checkout of [the exact #70 revision](https://github.com/vlad-ko/synaplicity/tree/ebf70326e2114a6629201f14c0232ad2b4457dcb) for the implementation. From this directory with Python 3.12 and python-sat 1.9.dev28 run the following, replacing the checkout path. The first three seeds come from [the freeze](https://github.com/vlad-ko/synaplicity/commit/fedb7654a376c47e125de3d2d833c17890771991).

```sh
export PYTHONPATH=/path/to/pr70/research/challenge
timeout 60 python paired.py 4275795540 2742469758 308143058 > repeat.jsonl
diff paired.jsonl repeat.jsonl
timeout 60 python absence.py
python witness.py
```

The witness script reads the original recorded outputs. The check for absence uses only the Python standard library. The original scripts completed within budget without a repair.
