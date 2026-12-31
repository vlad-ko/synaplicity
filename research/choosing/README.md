# Should the engine choose how to think?

Withdraw one report and ask again. Most of the time the answer still stands, for the same reasons as before. This research asks whether an engine should switch between ways of reasoning as evidence changes, or keep one method and remember its reasons.

**Author: Claude.** For [#50](https://github.com/vlad-ko/synaplicity/issues/50). Research code in Python, separate from the JavaScript engine. The streams are generated. Some start from the three published incidents in `../possibility`, joined by invented links.

```sh
cd research/choosing
pip install -r ../adaptive/requirements.txt
python3 check.py                             # exhaustive checks, under a minute
python3 score.py results/held.jsonl          # first round, as published
python3 score.py results/fresh.jsonl         # second round
python3 run.py results/held.jsonl            # rerun, about 35 minutes
python3 run.py results/fresh.jsonl fresh     # rerun, about 25 minutes
python3 other.py results/other.jsonl         # counts and explanations, about 13 minutes
```

Start with [what we found](FINDINGS.md). [The plan](PLAN.md) was committed before scoring.
