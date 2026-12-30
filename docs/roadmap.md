# Synaplicity roadmap

## How much work does a constraint cause?

Start with the [embedded space engine](spaces.md). It can preview and commit range exclusions, count and sample the remaining combinations, and revisit a version. Two workloads with the same answer can have very different storage costs.

The next experiment is to reduce that difference. Compare paired and separated dimensions under identical restrictions. Measure committed write latency, distinct nodes across history and filtered reads. Any ordering change must preserve historical counts and the declared order of sample rows. Compare against the enumerated reference before accepting a speedup.

## Evidence replay

The reader and local SQLite history work today. The [open epics](https://github.com/vlad-ko/synaplicity/issues?q=is%3Aissue+label%3Aepic) track the work below. Each task includes a way to check the result.

## 1. Which explanations still fit?

[Epic #12](https://github.com/vlad-ko/synaplicity/issues/12) includes [the first implementation](readings.md) of [competing readings](https://github.com/vlad-ko/synaplicity/issues/24). Preserve each explanation and its citations on one history. Compare against an [independent answer key](https://github.com/vlad-ko/synaplicity/issues/15) before adding [incompatible choices](https://github.com/vlad-ko/synaplicity/issues/16) and [late corrections](https://github.com/vlad-ko/synaplicity/issues/17).

## 2. Can a person rerun what an agent did?

[Epic #13](https://github.com/vlad-ko/synaplicity/issues/13) starts with [portable query examples](https://github.com/vlad-ko/synaplicity/issues/18). Use those to [retain a finding after telemetry expires](https://github.com/vlad-ko/synaplicity/issues/19) and [review suggested evidence](https://github.com/vlad-ko/synaplicity/issues/20). An agent must operate within the same permitted view as its host.

## 3. Does a shared service earn its keep?

[Epic #14](https://github.com/vlad-ko/synaplicity/issues/14) starts with [a four-role incident replay](https://github.com/vlad-ko/synaplicity/issues/21). Compare [handoff quality and time](https://github.com/vlad-ko/synaplicity/issues/22) with the team’s usual tools. [Benchmark storage](https://github.com/vlad-ko/synaplicity/issues/23) against that workload before choosing an adapter. See the [architecture discussion](store-architecture.md).

For a first contribution, take the answer key or query examples. [Describe the case](../CONTRIBUTING.md) with invented evidence. Link your pull request to the issue and record a result that would change the design.
