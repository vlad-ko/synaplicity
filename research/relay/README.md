# When two answers become three

January 1, 2027 · [Frozen plan](PLAN.md) · [R1](https://github.com/vlad-ko/synaplicity/pull/74) · Independent research outside the shipped engine

A workflow needs three services available together. Each is available 50% of the time. Each pair is available together 25% of the time. Should a downstream service accept a decision that requires at least a one-in-eight chance of all three?

| Four equally weighted patterns, with 1 meaning available | Each | Each pair | All three | Meets 12.5%? |
|---|---:|---:|---:|---|
| 000, 011, 101, 110 | 50% | 25% | 0% | No |
| 001, 010, 100, 111 | 50% | 25% | 25% | Yes |

These histories agree on all six numbers. Pairwise independence still leaves the joint decision unresolved. In the [follow-up](parity.py) all eight assignments are logically permitted in each scenario, including zero-weight ones. Both logical verdicts stay open. A zero modeled probability alone cannot establish a contradiction.

## R2 · How far can summaries go?

[Enumeration](grid.py) · [Output](grid.json). Allocate ten integer units of mass among the eight assignments in every possible way. With marginals a, b and c and pairwise intersections ab, ac and bc expressed in these units, let t be the mass on 111. Then 110 has mass ab − t and 100 has mass a − ab − ac + t. Expanding the other cells and requiring every mass to be nonnegative gives these tight limits.

- Lower = max(0, ab + ac − a, ab + bc − b, ac + bc − c).
- Upper = min(ab, ac, bc, 10 − a − b − c + ab + ac + bc).

Every t in this interval supplies a valid allocation by substitution. Without pairwise inputs the bounds are max(0, a + b + c − 20) through min(a, b, c).

Across 19,448 allocations, both formulas matched the extrema in every group. There were 1,331 distinct marginal summaries and 17,732 summaries including pairs. Pairwise information narrowed 16,878 of the latter groups, but 1,680 still admitted multiple answers. Multiplying the three marginal probabilities missed the joint answer in 18,453 allocations. On a separate expression, (A AND B) OR (A AND C), ordinary interval propagation always enclosed the truth, but in 16,479 allocations the upper bound exceeded the obvious ceiling P(A). Losing the shared A can cost precision even when the interval is safe. These are counts on an artificial grid. The opening example uses quarters and was run separately after scoring.

## R3 · Keep the shared evidence available

[Resolver and client](relay.py) · [Checks](check.json). Python processes exchanged JSON over pipes. A trusted producer installed a weighted table in a resolver. Each answer returned its numerator, denominator, method, logical verdict, scope and a reference to its matching assignments. The consumer sent the intermediate result back to compute (A AND B) AND C and (A AND B) OR A. All 19,448 allocations matched direct sums. The latter expression kept the probability of A, including when its evidence was reused.

The harness rejected 15 invalid combinations covering changed metadata, missing or altered packets, revoked ancestors, expiry and substitution across revisions. Two permitted controls still worked. The server keeps exact copies of packets and checks the retained dependency set for each operation. Only one context is installed at once. An expired reference returns unavailable, never a verdict about the claim.

[An additional test](parity.json) shows the limit of revocation. The resolver refused a new combination after revocation, while the consumer could still read a previously delivered number. Choose what to disclose before issuing a packet. A reference cannot recall copies. The caller, policy controls and installer are trusted test fixtures on one machine. This is no authentication or security evaluation.

## R4 · What does it cost?

[Raw timings](bench.jsonl). The inline client receives packed bitsets encoded in base64 and evaluates locally. The reference client makes two sequential calls. Both compute the same intersection of three random sets under uniform weights. Medians and nearest-rank p95 in microseconds over 31 repetitions. Byte totals count the serialized input and both outputs for inline. The reference total counts the input and both request/response exchanges. Initial installation and cleanup traffic are excluded.

| Worlds | Inline bytes | Reference bytes | Inline median / p95 µs | Reference median / p95 µs | Pack / install µs |
|---:|---:|---:|---:|---:|---:|
| 16 | 1,167 | 2,378 | 29 / 94 | 84 / 181 | 22 / 177 |
| 1,024 | 2,027 | 2,414 | 32 / 71 | 82 / 137 | 6 / 61 |
| 65,536 | 55,801 | 2,440 | 246 / 305 | 87 / 127 | 55 / 408 |
| 1,048,576 | 875,017 | 2,468 | 3,769 / 5,780 | 182 / 395 | 1,039 / 10,855 |

References lost at both small sizes. At the largest size, including one-time preparation gives roughly 11.0 ms for one reference chain versus 4.8 ms inline. Dividing the extra setup cost by the median saving suggests three chains to recover it, assuming the same inputs are reused. This is arithmetic on one timing run, not an independently measured threshold. Peak resolver RSS reached 14,592 KiB including Python. The state still scales with the world count. A compact reference moves work and storage to the resolver.

The resolver was already running. Timings include serialization, pipe calls where applicable and answer computation. Excluded costs include generating the worlds, durable storage, network delay, authentication, retention policy and cleanup. Inline ran first. Only one host and one random input per size. There is no evidence for a universal cutoff. The inline arm is suitable only for a consumer authorized to see the underlying truth sets.

## Direction

Offer a self-contained bound when it is enough for the caller's decision. When the decision falls inside the interval, ask for joint evaluation using compatible, authorized evidence. Keep unavailable distinct from open. In Unspoken Geometry, two interpretations built from the same sentence must retain that shared origin. No probabilities for human intentions follow from this test.

Next compare with sending a compact expression to a separately deployed resolver. Test changing grants while a query is running, two concurrent revisions, a missing resolver and a real second application. Keep the direct offline control.

## Reproduce

Use Python 3.12.16 on Linux x86-64. No third-party packages. From this directory run the commands below. Each original trial completed within 120 seconds, with no scoring repairs. Timing samples will vary.

```sh
timeout 120 python grid.py
timeout 120 python relay.py check
timeout 120 python relay.py bench
timeout 120 python parity.py
```

[Protocol commit](https://github.com/vlad-ko/synaplicity/commit/3e3ba8080b98469db307f8fee4978b4518af13c3). The probability bounds follow the classical method of constraining Boolean atom masses described in [Hailperin's treatment](https://www.fitelson.org/confirmation/hailperin_sentential_probability_logic.pdf). The connection between logical derivations and probability is established in [Probabilistic Databases for All](https://homes.cs.washington.edu/~suciu/gems-of-pods-2020.pdf). Our experiment asks which information needs to cross a service boundary.
