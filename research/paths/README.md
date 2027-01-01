# Show the next question, keep the long path available

January 1, 2027 · [Frozen plan](PLAN.md) · [First run](first.jsonl) · [Follow-up](refined.jsonl)

Did a message reach a device? An acknowledgement of server acceptance is close at hand. A negative answer rules delivery out in this model. A positive one leaves it open. A device receipt buried 1,000 links away would settle it either way. Neither tells us whether a person understood the message.

A developer could show **Check the device receipt** with a lower-cost alternative **Check server acceptance first**. The [experimental result](refined.jsonl) contains both references. A client can request the endpoint and its distance without downloading each intervening record. Costs are invented units. The application supplies what observations mean and how much they cost.

## What held

- R5. At 1, 10, 100, 1,000 and 10,000 links the decisive recorded fact yielded the same established answer as full replay. At 1,000 links the reader visited 1,002 nodes including a side branch. It worked in 16 batches of up to 64 nodes and retained 1,002 parent entries. The final reply was 101 bytes. A partial search stays explicitly partial.
- R6. All 3,584 combinations of a nonconstant four-world target and two Boolean observations matched independent grouping by observed outcomes. At all depths the search found a jointly decisive pair where neither check alone ruled in or ruled out the claim. In the three-bit parity case no pair sufficed. An empty list means nothing found within the two-check limit.
- R7. Three cross-scope or revoked continuation attempts were rejected. The visible messages matched for all 25 pairs of graphs with and without a hidden shortcut. Revocation also blocked endpoint expansion. This is a trusted, local session with synthetic labels and a fixed view. Timing leakage, authentication and concurrent policy changes were not tested.

## Where we were wrong

The [first ranking](paths.py) placed an expensive pair second when one of its members already guaranteed the answer. This crowded out a cheaper check that sometimes helps. The [follow-up](refine.py) drops pairs containing a decisive singleton and keeps pairs whose value emerges only together. It also consumes progress pages at the host up to a budget. At 1,000 links in the receipt example, the first run emitted 1,651 bytes across 16 messages. The follow-up returned one 247-byte answer. A 20,000-link extra case hit the 200-batch cap, then completed on resume.

The maximum individual response was 265 bytes initially and 247 after refinement across the 25 fixed cases. These are measured sizes for short labels, not a general byte guarantee. There is no automatic hard cap on arbitrary text. Local references require session context. The trace points to a decisive record in this fixture, not a general proof certificate.

## Boundaries and next test

The graph represents discoverability. It has a cycle and a side branch, with at most three candidate checks. It is already indexed and filtered for the observer. The test does not infer a real dependency graph, read a remote store or discover unknown dimensions. Memory grows with visited nodes. Searching every pair is quadratic in candidate count. Test wide graphs next, including time spent ranking and the opportunity cost of missing a jointly decisive pair.

Early stopping assumes consistent evidence that only narrows a fixed set of worlds. With later withdrawals or contradictory evidence, establish coverage of the relevant revision before making that guarantee. An observation that would settle the answer if obtained is distinct from evidence already in hand.

Reproduce from this directory on Python 3.12 using `python paths.py` and `python refine.py`. No third-party packages. Compare semantic fields independently of elapsed time. No engine changes.
