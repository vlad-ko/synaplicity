# One missing sensor or one missing clock?

A station report needs a sensor and a clock. A local fault removes one route. A clock fault can undermine every report simultaneously. The question for a developer is whether preparing a view earns back its cost before the next revision.

## Research question

[Acar et al., An Experimental Analysis of Self-Adjusting Computation](https://www.cs.cmu.edu/~guyb/papers/ABBT06.pdf), abstract and introduction, describe updating results through dependencies and memoization. Our narrower experiment varies the reach of a change on a fixed graph. It does not reproduce their algorithm or benchmark.

Every intermediate record here requires all its parents. Only terminal claims accept alternative proofs. Consequently an omitted input invalidates all downstream intermediate routes. Stop at the claim boundary, keep every surviving route ID, and reset only visited flags. A reading or executable rule can break this shortcut. Such views retain the general evaluator.

## Reproduce

```sh
node --test tests/withdrawal.test.mjs tests/platform.test.mjs
node benchmarks/withdrawal.mjs
```

The [fixture](../benchmarks/withdrawal.mjs) has 1,024 local sensors, one clock and 64 reports. Each site has parallel checks, a join, 93 synthetic relay steps and a final route with a shortcut to the source. Repeated steps deliberately stress depth. They add no independent evidence. The entire 100,417-record graph compresses to 1,024 pairs of source requirements. That makes a short route list a serious competitor.

All three paths must agree on claim identity, status, change and surviving route IDs after every query. The simple programs assume this fixture, with complete visibility and no custom rules. Setup starts after generating the data. Each case drops eight warmups, rotates execution order and checks equality outside the timer. The engine timing includes projecting the result to the common fields.

## One local run

Node 24.24.0, Linux x64. Median milliseconds per comparison, followed by p95 in parentheses. These are warm in-process timings. Setup is one observation per program.

| Withdrawal | Samples | Full scan | Flattened routes | Prepared engine |
|---|---:|---:|---:|---:|
| One sensor | 120 | 4.480 (6.481) | 0.336 (0.567) | 0.035 (0.113) |
| All 16 sensors for one report | 80 | 6.359 (8.289) | 0.508 (1.098) | 0.047 (0.119) |
| Shared clock | 24 | 20.775 (30.786) | 0.416 (2.133) | 1.175 (1.368) |
| Setup | 1 | 15.43 | 202.89 | 547.11 |

An earlier experiment sorted small affected subsets and scanned the original order for broad changes. Its median clock withdrawal took about 108 ms. We discarded that approach for this workload. The compact route list still wins the global case on median and prepares faster. The clock sample is too small for reliable tail estimates.

For exclusively local queries the setup difference versus flattened routes takes roughly 1,144 calls to recover at these medians. A frequently rebuilt view may never get there. Test recorded workloads, memory, wide independent source sets, frequent corrections and a compiled source-to-route index before choosing a default for production. No claim about performance on persistent histories or semantic interpretation follows from this fixture.

## Next challenge

[Research on query resilience](https://db.khoury.northeastern.edu/files/pods2020-Resilience.pdf) motivates asking which smallest set of allowed withdrawals could remove all support. First define the allowed sources, compare against exhaustive enumeration on tiny cases and preserve ties. The current API only evaluates supplied sets. Returning a minimum set is a separate problem.
