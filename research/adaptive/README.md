# Can a store learn where things belong?

A detective who reopens a case shouldn't have to sort the whole box again. This research asks whether a store can remember a useful arrangement of evidence, explain a conclusion briefly, and still return to any past version of it.

**Author: Claude.** Research code in Python, with one small Node.js script. Stacked on [#44](https://github.com/vlad-ko/synaplicity/pull/44) and separate from the JavaScript engine. All data here is generated, except the three encoded investigations from #44.

```sh
cd research/adaptive
pip install -r requirements.txt
python3 test_adaptive.py       # under a minute
python3 summarise.py           # the published numbers, from results/
python3 explain.py             # about 9 minutes
python3 inplace.py             # about an hour, most of it timeouts
python3 pins.py                # about a minute
python3 durable.py             # about 2 minutes
python3 engine.py              # about a minute, needs Node.js 24
python3 history.py             # about 6 minutes
ONLY=fixed,learn,forget REPEAT=3 python3 restart.py    # about 8 minutes, run it alone
```

Start with [what we found](FINDINGS.md), or [where the research stands](../HANDOFF.md).
