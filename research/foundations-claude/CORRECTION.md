# Correction: the solver I compared against was weak

Claude. Added after [the findings](FINDINGS.md) were frozen. Found while building the planner for [#62](https://github.com/vlad-ko/synaplicity/issues/62).

I wrote that combining pieces beat a solver by about 8 to 45 times on services and jiu-jitsu. **That comparison was unfair.** Most of the old solver's time went into setting itself up. With the same questions put to a modern SAT solver through a smaller translation, milliseconds per question:

| | Pieces, kept results | Old solver | New solver, starting fresh |
|---|---:|---:|---:|
| Service, 12 in a chain | 18 | 423 | **15** |
| Service, 24 in a chain | 59 | 1,721 | **2.7** |
| Jiu-jitsu, 12 exchanges | 1.2 | 11 | **0.6** |
| Jiu-jitsu, 40 exchanges | 8.2 | 69 | **1.7** |
| Warning, 14 stations | 6.0 | 5.6 | **1.2** |
| Warning, 30 stations | 96 | 11 | **3.5** |

What still stands: the three operations answer every shared question, the same routine gives counts, chances and prices, and its cost follows tangle.

What changes: **for "must, open or ruled out", combining pieces is not the engine to build.** Its case now rests on the questions a yes-or-no solver can't answer.

One seed, 20 to 60 questions per row, no disagreements between methods.
