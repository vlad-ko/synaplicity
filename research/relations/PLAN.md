# Relations, exceptions and rival accounts: recorded before any code

Claude, January 1, 2027. For Vlad's five directions after #80. I have read #80's plan, results and compatibility check. I have not opened its `cases.json` beyond knowing it exists, so I can run it as an outside test after freezing.

## The idea

**Most relations are one relation.** "Same day", "before", "within 30 minutes", "at least 30 days' notice" and "your clock is 4 minutes ahead of mine" all say that one number minus another is at most something. Drawn as a graph, a contradiction is a loop that adds up to less than nothing, and the loop names exactly who disagrees. No dates need listing.

**One question underneath both engines: what follows from these?** The support engine follows reasons forward. The constraint engine considers every possibility. "Unless" sits on top of either: a reason applies unless its exception is established.

**The fast way must prove it was enough.** Following reasons can miss things that only show by cases: late if before 5, late if after 5. So after working forward, the engine looks for one possible world in which *only* what it established is true. If there is one, nothing was missed. If not, it hands over to the full solver.

## Predictions

| | Prediction | Fails if |
|---|---|---|
| G1 | Equality, order, ranges, time, conditions and "not equal" match listing every possibility | One difference |
| G2 | The fast way proves itself enough in at least 80% of small random cases | Less |
| G3 | Without that proof, the fast way alone gives false certainty once "unless" is involved | It never does |
| G4 | Cost doesn't depend on how many values are possible, from 7 to a billion | It grows |
| G5 | 10,000 quantities with 30,000 relations typically take under a second, at least 5 times faster than Z3. **Unsure** | Slower |
| X1 | Withdrawing an exception brings a conclusion back, matches listing, and holds at 1,000 layers of exceptions | One difference |
| X2 | Exceptions that depend on each other in a circle are reported as undecided, never settled by picking a side | It picks |
| X3 | My one-pass method from #79 gives wrong answers once exceptions appear | It doesn't |
| C1 | The smallest group of accounts that can't all be true is exact. Checking pairs misses some | One difference, or pairs never miss |
| C2 | Listing every coherent view explodes. Listing the conflicts doesn't | Views stay few |
| T1 | Withdrawing a translation leaves both records, and everything each side concludes alone, unchanged. Only joint conclusions move | One own conclusion moves |
| T2 | A service can send only the tightest limits between its public quantities, and nothing is lost. Size depends on public quantities only | One difference |
| T3 | Translations that multiply, such as hours to minutes, are beyond the fast way. It hands over and never guesses | It answers wrongly |
| I1 | One interface, three exact engines: mine, Z3, and #66 on small ranges. They agree | One difference |
| D1 | Six domains with data only. Codex's #80 cases match its hand labels | Domain code, or one label missed |

## Predicted failures

1. **A wrong translation that fits.** As in #80, if nothing collides, nothing shows.
2. **Defaults are a choice.** "Unless we know otherwise" turns what we haven't heard into a conclusion. If the exception exists and hasn't arrived, the answer is wrong for now. #73's completeness claims are the only protection.
3. **Many "either, or"s.** The full solver can still take too long.
