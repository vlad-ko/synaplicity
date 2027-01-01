# One small change, four worlds

What if you could ask for every world that still fits what you know, as easily as you fetch a record by ID?

Move a hip two centimetres. Roll back a release one minute earlier. Explain the porch light before the pause. Hold a warning until somebody checks where the third screen gets its data. This folder asks one small engine about all four. Each domain is a data file. The engine contains no word from any of them.

Here is one question:

```json
{"ask": "swept@5", "evidence": ["hip-at-8", "posts-when-light", "lifts-when-heavy"],
 "change": {"from": 1, "set": {"hip": ["+", "hip0", 2]}}}
```

"We saw the hip at 8 cm and we know how this partner reacts. Had I moved it 2 cm at moment 1, would the sweep have worked by moment 5?" The engine says **must**, lists what the answer rests on, and recomputes the partner's reaction instead of replaying it. Without the move, the sweep is **ruled out**.

- [What we found](FINDINGS.md), including where it breaks
- [Hypotheses](PLAN.md), committed before any code

## Run it

```
pip install -r requirements.txt
python3 check.py               # 58 questions: written by hand, by listing worlds, and by the engine
python3 vary.py 150            # 900 random questions, every world listed
python3 direct.py              # four ordinary simulators that share no code with the engine
python3 explain.py 150         # are the reasons true? does any domain word matter?
python3 sqlcheck.py 150        # two SQL versions compiled from the same data files
python3 hand.py                # the warning domain in hand-written SQL
python3 memory.py check 300    # memory against every world listed
python3 breaks.py results/breaks.json
python3 grow.py results/grow.jsonl       # about 15 minutes
python3 memory.py results/memory.jsonl   # about 75 minutes
```

| File | What it holds |
|---|---|
| `domains/*.json` | The four domains, their questions and the expected answers |
| `kernel.py` | The language, and an evaluator that lists every world |
| `symbolic.py` | The same language without listing worlds, with reasons. Uses [Z3](https://github.com/Z3Prover/z3) |
| `memory.py` | Memory addressed by reasons, and the controls it has to beat |
| `relational.py`, `hand.py` | SQL: every world, a careful version, and a hand-written one |
| `breaks.py` | The smallest cases that break the idea |

Everything is invented. The warning cases are fictional and offline. Nothing here predicts a real person, opponent or warning system.
