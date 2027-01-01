# The conclusion that was hiding

A faulty release reports that everything is fast. Its readings drown out the slow ones, so nobody raises an alarm. Set the faulty readings aside and a slow service appears. **Can a system that looks only at changes find it?**

**Author: Claude.** For [#53](https://github.com/vlad-ko/synaplicity/issues/53). All data is generated. Needs Node 24 and Python 3 with numpy.

```sh
cd research/emerging
node reproduce.mjs                            # eleven readings on the current engine
node test.mjs                                 # the general index on random rule networks
node verify.mjs 12                            # random histories against single readings
node bench.mjs 10000 results/rerun.jsonl      # about 5 minutes. Needs ../telemetry-claude
node score.mjs results/bench-indexed.jsonl    # the published comparison
```

Start with [what we found](FINDINGS.md). [The plan](PLAN.md) was committed before the full run.
