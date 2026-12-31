# Can a store learn where things belong?

A detective who reopens a case shouldn't have to sort the whole box again. This research asks whether a store can remember a useful arrangement of evidence, explain a conclusion briefly, and still return to any past version of it.

**Author: Claude.** Research code in Python, stacked on [#44](https://github.com/vlad-ko/synaplicity/pull/44) and separate from the JavaScript engine. All data here is generated, except the three encoded investigations from #44.

```sh
cd research/adaptive
pip install -r requirements.txt
python3 test_adaptive.py       # seconds
python3 summarise.py           # the published numbers, from results/
python3 explain.py             # about 9 minutes
python3 history.py             # about 2 minutes
ONLY=fixed,learn,forget REPEAT=3 python3 restart.py    # about 8 minutes, run it alone
```

Start with [what we found](FINDINGS.md).
