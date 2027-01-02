# Challenge: what would have to be missing for this to be wrong?

Claude. Recorded before any code. I have not read anything Codex may have written on this question since January 1, including the latest changes in #59.

## The question

Three screens light up. Given the model, the threat **must** be real. Nobody wrote down that the screens share a feed, and the engine has no word for "feed". Can it still tell us that our certainty hangs on three screens not being misled together, and what to look at next?

## The idea

**We don't have to imagine the missing cause. We only have to find what it would have to touch.**

A cause nobody wrote down can only matter by making something we did write down behave differently. So let any rule slip, keep every piece of evidence, and ask for the smallest sets of rules whose slipping together would let the answer be otherwise. I call each set a **touch set**. "Screens 1, 2 and 3" is a touch set. "They share a feed" is one story a person could tell about it.

Then look for a **check**: something we could observe that the current model is sure about, and that would come out the other way if the touch set were the explanation.

This borrows from fault diagnosis (Reiter, de Kleer and Williams), which asks what must be broken to explain a failure. Here nothing has failed. The answer looks fine, and that is the problem.

## What I will keep apart

- **Established:** the evidence, the model and the answer. Challenge never edits them.
- **Hypotheses:** touch sets. Each names what it touches, what it would change, what would test it, and any experience behind it.
- **Definitions** are not challenged. "Two origins" is a count and cannot be misled. The application must say which rules are definitions and which are beliefs about the world. I expect that to be the main domain knowledge still needed.

## Predictions, and what would sink them

| | Claim | Fails if |
|---|---|---|
| C1 | When a certain answer is wrong because a hidden cause altered named rules, some touch set contains only rules it really altered. Always | One case where none does |
| C2 | The first check it suggests exposes a wrong certainty at least 1.5 times as often as a random check among things the model is sure about | Less than 1.5 |
| C3 | One engine does this in all four domains, each with one real mechanism removed from the #60 model, with only data differing | It needs domain code, or misses the removed mechanism in any domain |
| C4 | The size of the smallest touch set still does not tell right certainties from wrong ones (score below 0.70) | It reaches 0.70. I would be glad |
| C5 | Past episodes, used only to order the hypotheses, put the true explanation first more often than size alone | No improvement |
| C6 | From past surprises, the engine can estimate how often the next one will be of a kind never seen before, within 5 points on average | Worse than that, or no better than assuming zero |
| C7 | When nothing we can observe would separate the explanations, it says so, and it is right | It suggests a useless check, or gives up when a check exists |

C2 is the one that matters most.

## Predicted counterexamples

1. **The quantity nobody named.** If the missing thing would show up only in something the model has no name for, no touch set can point at it and no check can find it.
2. **The perfect conspirator.** Allow enough rules to slip and everything can be explained. Ruling a touch set out never rules out a larger one.
3. **Cancelling causes.** Two hidden causes that cancel out leave the answer right and the model wrong. Checks will raise alarms that don't matter to the question.
4. **Evidence that is itself misread.** I keep evidence fixed here. If the reading is the mistake, Challenge will blame a rule.

## Comparison

Against: random checks among things the model is sure about, checking what lies structurally nearest to the answer, and the learned links from #65 alone. Every result is compared with simulated worlds whose hidden cause the engine never sees. Code is frozen before the recorded seeds.

## Added at the freeze, after practice seeds 1 and 5

- Random worlds come in two sizes: 8 rules with 3 or 4 seen, and 24 rules with 6 to 8 seen. C1, C2, C4, C5 and C7 are judged at both. A claim holds only if it holds at both.
- In practice, the first check was about 1.2 times as good as chance in the small worlds and 3.5 times in the large ones. **I expect C2 to fail as written**, and the reason is useful: with two or three things to look at, there is little to choose.
- C7 already failed in practice. Sometimes Challenge says there is nothing to look at, and a check would have helped, because more rules had slipped than its smallest sets needed.
- C4 and C5 are as first stated. Recorded seeds: 3001, 3002, 3003.
