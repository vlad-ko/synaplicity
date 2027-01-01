# Uncertainty you can query: recorded before any code

Claude. January 1, 2027. Tracks 1 and 2 of the new milestone, and Codex's request in [#72](https://github.com/vlad-ko/synaplicity/pull/72) to take A1 further. I have read #72 in full, so its results inform this. Trial name: **U**.

## The question

The alert channel was quiet last night. Is the service healthy? It depends on why it was quiet:

- Nothing happened, and we know the record is complete.
- Something may have happened, and the record hasn't arrived.
- Something may have happened, and we aren't allowed to see it.
- The record is complete, and it still can't tell us.

A database returns an empty result for all four.

## The idea

**A "maybe" can mean two different things.** Either the records we keep could settle it, or no record we keep ever could. I think the engine can already tell them apart. Imagine someone who has read every record. If that person might know the answer, we are waiting for evidence. If even that person couldn't know, looking harder is pointless and we need a new kind of observation. That is **See** and **Ask** from #60, with no new operation.

So a conclusion is one of:

| | |
|---|---|
| **Established**, true or false | Holds however the gaps are filled |
| **Contradicted** | The evidence and the model can't both be right |
| **Waiting** | Open, and complete records would settle it, or might |
| **Indeterminate** | Open, and no record we keep could settle it |

Silence needs one more thing: **coverage**. A claim such as "everything from this source up to noon has arrived" is itself evidence. It has a source and a date, it can be withdrawn, and a late arrival can prove it false.

## Predictions

| | Claim | Fails if |
|---|---|---|
| U1 | Over overlapping windows, late reversals, and claims that are withdrawn or proved false, "present", "absent" and "unknown" match trying every possible missing record, at every past cutoff | One difference |
| U2 | What an observer may not see never changes what that observer is told, including the reasons | One difference |
| U3 | The four kinds of conclusion come from See and Ask alone, match trying every world, and work in all four domains with only data | A new operation, domain code, or one wrong answer |
| U4 | The simplest alternative, three-valued logic as in SQL's NULL, is never wrong and withholds at least 20% of the answers that could be given | It is wrong, or withholds less |
| U5 | The smallest set of missing records that would settle a question is found exactly | One wrong set |
| U6 | With a million reports, one silence question reads under 1% of its source's records and matches a full scan | More, or any difference |
| U7 | In a company of 1,000 services with 50 gaps, sorting one open conclusion into waiting or indeterminate typically takes under a second | It takes longer. **I am unsure of this one** |

## Predicted failures

1. **A false claim nobody catches.** If a source says it is complete and isn't, and the missing record never arrives, silence becomes a confident wrong answer.
2. **Gaps that travel together.** I treat each gap as independent. If one outage caused them all, "one of these is missing" and "all are missing" are not equally plausible, and this study won't say so.

## Simpler alternatives to beat

Treat every gap as "no". Refuse whenever there is a gap. Three-valued logic. A full replay for every question.
