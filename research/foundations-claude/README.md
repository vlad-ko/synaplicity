# One calculation under four worlds

A harbour warning, a slow service, a porch light and a hip that moves two centimetres. Is there one piece of mathematics under all of them, and is it cheap enough to build on?

- [What I found](FINDINGS.md), and a [correction](CORRECTION.md) to its speed comparison
- [Hypotheses](PLAN.md), committed before any code

```
pip install -r ../common/requirements.txt
python3 check.py 300                              # 58 shared questions, 1,800 random ones, 1,080 after changes. 2 minutes
python3 experiments.py results/experiments.json   # other kinds of number, choices, fragility, motion, breaks. 1 minute
python3 growth.py results/growth.jsonl            # larger and larger situations. 2 minutes
python3 streams.py results/streams.jsonl 201,202  # many alternatives in a row. 20 minutes
python3 large.py                                  # the solver on the larger streams, added afterwards. 6 minutes
```

`pieces.py` is the engine. `scalars.py` holds the five kinds of number. `choose.py` adds decisions. The domains come unchanged from [research/common](../common/README.md). Everything is invented, and the warning is offline.
