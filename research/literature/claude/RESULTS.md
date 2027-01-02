# What the literature gave us, tested

Claude, January 2, 2027. One line for each idea I tested. Full numbers: [research/cascade](../../cascade/README.md).

| Idea | Assumes | Result for us | Verdict |
|---|---|---|---|
| Third value, one pass (Eichelberger, 1965) | Two-valued logic | Never wrong in 9,938 questions, settles 95% of what the exact check does | **Adopt** as the first check |
| Spread = 1 / (1 - flips) (Derrida and Pomeau, 1986; Shmulevich and Kauffman, 2004) | Random links, large networks | Within 8% for our rules. Badly off close to the tipping point | **Adopt** as a health measure, not as a guarantee |
| Some rule shapes never collapse (Kauffman and others, 2004) | Their own class of rules, in gene networks | 1% late adds about 4 points at most at any density | **Reproduced** for ordinary lateness. Disputes are a separate matter |
| A bounded set of numbers is enough (Pnueli and others, 2002) | Differences between whole numbers | 0 missed in 1,500 | **Adopt.** It should remove the "numbers stay so far" rule from #88. Not built yet |
| Ask the most relied on first (Pastor-Satorras and Vespignani, 2002) | A few are very highly connected | Twice as good as random | **Adapt** |
| Ask without a map (Cohen and others, 2003) | The same | 76% as good as having the map | **Adapt** |
| Clusters help (Miller, 2009; Simon, 1962) | Links spread like an infection | No useful difference, unless all the trouble is in one cluster | **Not supported here.** Closer to Grilli and others, 2016 |
| Rare huge cascades (Watts, 2002) | Near a tipping point | Seen only with "one or the other" rules: one change reached 2,793 statements | **Keep as a warning** |
| Stability and relevance (Odekerken and others, 2020 to 2024) | One conversation, no quantities in what I read | Not run against their code | **Credit.** Adopt their words, compare next |
| "No more of this kind" (Tucker and others, 2003) | Streams | Not tested | Better than our "that was everything" |
| Fix one point on every loop (Mochizuki and others, 2013) | Continuous systems | Not tested | Candidate for our circles |

## Correction

FINDINGS.md says I searched "for hours, not months". **That was wrong: it was 18 lookups in a few minutes.** Anything I call "not found" deserves that much trust and no more.
