# What could we have known at the time?

At 11:35 on 18 November 2025, Cloudflare engineers were chasing the wrong cause of an outage. A postmortem tells you the answer. This research asks a different question: with only what was known at 11:35, which explanations were still possible, and what would have separated them?

**The ambition** is a store that keeps every explanation the evidence still allows, and updates all of them when a fact arrives or is withdrawn.

**Status.** Research code in Python, separate from the JavaScript engine. It answers ten defined questions about cases up to a few hundred linked unknowns. There is no persistence, concurrency or access control. People supply the unknowns, the records and the relationships. Nothing here infers them.

## Try it

From this folder, with Python 3.13:

```sh
pip install -r requirements.txt
python3 replay.py
```

Part of the Cloudflare replay:

```text
11:35 UTC (29 worlds over 9 unknowns)
- attack-is-the-cause: possible
- proxy-is-the-common-cause: possible

13:05 UTC (94 worlds over 16 unknowns)
- kv-is-the-cause: unsupported
- proxy-is-the-common-cause: necessary (needs inferences)
```

At 11:35 three explanations were alive and none was established. Engineers routed two services around the proxy at 13:05 without knowing it was the cause. The recovery that followed is what established it. It did not settle why, and an attack stayed possible until 14:30. Each answer is checked against a copy of the case holding only the records known by then, so later facts cannot leak backwards.

"Needs inferences" means the answer depends on a step the source does not spell out. Every record in [`postmortems.py`](postmortems.py) is marked documented, inferred or assumed, and its disclosure time sourced or estimated.

## Then

- [What we found](FINDINGS.md), including a correctness bug in the first version
- [What each operation means](SPEC.md), written without reference to an implementation
- Encoded cases: [AWS](cases/aws.json), [Cloudflare](cases/cloudflare.json), [Hawaii](cases/hawaii.json)

## Check it

```sh
python3 test_replay.py         # a decision may rest only on what came before it
python3 test_order.py 500      # recording order must not change answers
python3 test_all.py 1500       # random cases against two separate checkers
python3 test_all.py incident   # a 20-unknown fictional incident, about 3 minutes
python3 mutants.py             # seven broken engines, all must be caught
python3 measure.py > results/measure.jsonl && python3 summarise.py    # about 40 minutes
```

`oracle.py` and `brute.py` are the two checkers. `engine.py` uses decision diagrams, `satengine.py` a constraint solver, `ganakengine.py` an exact counter. `ordering.py` chooses internal order and `portfolio.py` links cases together. `provsql_bench.py` needs PostgreSQL 16 with ProvSQL. `otel-compose.yaml` comes from the OpenTelemetry demo at commit a062719f under [Apache 2.0](otel-compose.LICENSE).
