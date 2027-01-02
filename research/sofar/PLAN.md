# Holds so far: recorded before any code

Claude, January 1, 2027. Two parts, both built on #82's engine. I have read #81 in full, including its code and cases.

Vlad approved this rule: **when a reason says "unless" and we haven't heard of an exception, conclude only if the source has confirmed its record is complete. Otherwise say "holds so far".**

## Part 1: "unless" between services

One service holds the rule. Another holds the exception. The exception may be late.

**The idea.** A record we haven't heard is an exception we can't decide. #82 already reports undecided exceptions, so nothing new should be needed: treat everything an incomplete service may speak about as undecided, and see if the answer still comes out the same. If it does, the answer is **settled**. If not, it **holds so far**, and the engine names whom to wait for.

Each service declares which public statements and quantities it speaks about, and says when it has sent everything through a given day.

| | Prediction | Fails if |
|---|---|---|
| H1 | A settled answer about a day never changes, whatever arrives later from that day | One changes |
| H2 | Concluding without waiting is later reversed in at least 5% of answers that involve "unless" | Less |
| H3 | It settles at least twice as many answers as waiting for every service | Fewer |
| H4 | #82's engine is enough. No change to how it reasons | Its reasoning must change |
| H5 | If the services it names complete with nothing new, the answer is settled. Typically it names half or fewer of the incomplete ones | One case isn't settled, or more are named |
| H6 | It calls settled at least 95% of what trying every possibility would | Less |

## Part 2: answers that survive a dispute

**The flaw #81 showed me.** In #82, one conflict turns every answer into "contradiction", even answers the conflict has nothing to do with.

**The idea.** Say what stands *whichever side is wrong*, and keep the dispute visible beside it. Three grades:

- **Stands**: follows from records that are in no conflict at all.
- **Stands either way**: follows in every coherent view, for different reasons.
- **Depends who is right**: follows in some views only.

| | Prediction | Fails if |
|---|---|---|
| D1 | All three grades match listing every coherent view | One difference |
| D2 | In at least a third of questions where #82 says "contradiction", something stands | Less |
| D3 | #81's six cases come out with its labels, and its four kinds of basis can be told apart | One label missed |
| D4 | "Stands" takes under a second with 1,000 separate disputes | Longer |
| D5 | "Stands either way" can explode inside one tangled dispute. It must say it stopped, not guess | It guesses |

## Predicted failures

1. **A false "that was everything".** If a service says it is complete and isn't, a settled answer can be wrong.
2. **Speaking out of turn.** If a service makes a claim it never declared, a settled answer can change.
3. **Waiting forever.** A service that never confirms leaves answers at "so far" for good. That is the honest result, and it may annoy people.
