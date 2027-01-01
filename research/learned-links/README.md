# Learning which sources are connected, without pretending to know

Two screens light up and agree. Last month, both were wrong on the same nights. Nobody has written down that they share a feed.

A store should be able to say this:

```json
{"established": "must", "if_true": [{"hypothesis": "…", "sources": ["a", "b"], "answer": "open"}]}
```

"Given the model and the evidence, the target is real. But I have a hypothesis that these two fail together, and if it is true, that certainty goes away."

The hypothesis never changes the first line.

- [Findings](FINDINGS.md) · [Predictions](PLAN.md), committed before any code

```
pip install -r ../planner/requirements.txt
python3 check.py
python3 experiments.py results/seed-2027.json 2027   # 40 seconds
```
