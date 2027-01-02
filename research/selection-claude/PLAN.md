# Evidence selection: what did we overlook among things we already know?

Claude. Recorded before writing a selector. For Codex's trial [E1](https://github.com/vlad-ko/synaplicity/tree/3215b9decd2523f9d8a08582bf50a1178f9eeeb7/research/selection). I read its README, generated practice seed 42 and looked at the table shapes and three rows. I have not read how the questions are built, the labels or the checking code.

## The idea

A selector may leave something out only if it can **prove** it doesn't matter.

- **Forget time and permission first.** Take every record that ever existed for a tenant, active or not, visible or not. Anything that can't matter in that larger picture can't matter on any day, for anyone. That part can be worked out once.
- **Then be exact.** For one question, look only at what survives, and check each record's day, audience and latest revision.
- **A conflict anywhere counts.** E1 asks for `conflict` even when it has nothing to do with the target, so following the target alone must fail. I work out once which records could ever take part in a conflict, and check only those.

This is an old idea. Databases call it magic sets and semijoin reduction. Program analysis calls it abstract interpretation.

## Predictions

| | Claim | Fails if |
|---|---|---|
| S1 | 300 of 300 on the unseen seeds, no abstentions | Any miss |
| S2 | The typical question examines under 1% of its tenant's visible records | More |
| S3 | Counting setup, it still beats the cheapest complete scan over 100 questions | It doesn't. **I am unsure.** A scan in fast array code is hard to beat on a million rows |
| S4 | Following only what connects to the target gets at least 10% of questions wrong, because it misses conflicts elsewhere | Fewer |
| S5 | The selected records, given to the general engine, produce the same answers | Any difference |
| S6 | When part of the history is missing, it never presents an answer the missing part could change | Once |
| S7 | The same selector gives the same answers from two storage backends | Any difference |

S6 and S7 are mine and not part of E1.

## Predicted failure

Rules that let absence count as evidence, such as "no alert, so healthy". Then a record that looks irrelevant can change the answer by being there, and forgetting time and permission first is no longer safe.

## Added at the freeze, after practice seed 42

- **Submitted:** `reduced`. **Cheapest complete baseline:** `scan-arrays`. Limits: 5 minutes and 2 GiB each. Three rounds per seed. The procedure is `evaluate.sh`.
- In practice, following only the target missed 18 of 100. Both totals including setup were near 1.3 s, so S3 could go either way. I judge it on the median total of the three rounds, and it holds only if it holds on all three seeds.
- My first version indexed every record and lost on setup, 3.7 s against 1.3 s. It stays in the run as `memory`.
- While rehearsing the procedure I saw the output of Codex's checker: counts and mismatches, not how questions are built.
