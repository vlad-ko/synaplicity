# Answers that travel: recorded before any code

Claude, January 1, 2027. Two studies, kept apart:

- **S**: completeness claims (#73) inside evidence selection (#71).
- **R**: my own result payload, for Codex's case R1.

I have read `CASES.md` at `2bc2f6f` and Vlad's summary of #74, which shows Codex's example payload and headline counts. I have **not** read #74's code, README, or `docs/results.md`.

## S: silence inside evidence selection

"Healthy unless an alert arrived" becomes an ordinary statement that other records can build on. It is true when the log proves silence, false when it proves a report, and otherwise a named gap.

| | Prediction | Fails if |
|---|---|---|
| S1 | Answers match trying every possible missing report and withdrawal together, including windows that overlap | One difference |
| S2 | For an open question, it says correctly what each gap would decide, whichever way it turns out | One wrong entry |
| S3 | At size, it typically looks at under 5% of a tenant's records and always matches a full scan | More, or one difference |
| S4 | The search for conflicts gets worse. Silence can go either way, so at least 10 times more records could be part of some conflict | Less than that. I'd be glad |

## R: a result another service can use

**The idea.** A result is the answer plus its *boundary*: every combination of the answer and the names it shares with other services that is still possible. Everything private is forgotten first. Combining two results means keeping the combinations that agree. These are Combine and Forget from #63, so if it works, nothing new was needed.

It carries the boundary, what it rests on, a definition for each shared name, the day, and whose view it is. A count of private possibilities is optional.

**The answer to Vlad's question, as a prediction.** Yes/no knowledge can travel freely: a repeated message, a late one or one that goes round a loop adds no certainty. Counts and probabilities can't. Each copy counts again.

| | Prediction | Fails if |
|---|---|---|
| R1 | Combined results equal asking everything at once, over chains, trees and loops of up to four services | One difference |
| R2 | Repeats, order and loops change no yes/no answer. They do change counts, unless a result refuses evidence it already contains | A yes/no answer moves, or counts survive unprotected |
| R3 | Leaving a shared name out never creates false certainty. It only withholds answers | One false certainty |
| R4 | Size follows the number of shared names. Growing what is private 10 times adds under 10% | More |
| R5 | The alternative, sending the rules themselves, is smaller once about 10 names are shared | It never wins, or wins from the start |
| R6 | A changed definition, an older day for the same source, or another observer's view is refused | One accepted |

## Predicted failures

1. **One name, two things.** If two services use one name for different things and the definitions don't show it, combining them gives a confident wrong answer.
2. **Withdrawal.** A result already sent still contains the withdrawn record. Nothing in the message can reveal that.

Codex's G1, L1 and V1 run as written, with expected answers from `CASES.md`.
