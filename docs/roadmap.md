# Synaplicity roadmap

The [Synaplicity storage charter](https://github.com/vlad-ko/synaplicity/blob/a8fb6c31adea4a681b6d3c1bfee8b6f9b0eec7b4/docs/charter.md) sets the storage priority. The case below is a developer demonstration of optional evaluation.

## Developer experience · From a case to a new application

[What if one of them lied?](../README.md#what-if-one-of-them-lied) is the flagship developer example. The first slice has five people, five station reports and one independent broadcast. It uses the existing evidence reader.

1. **Explore.** Let a fresh reader set aside one source, identify which alibis reopen and trace the surviving route. Check that restoring the source returns the original answers.
2. **Remix.** Watch a developer replace the clock with a source from another domain. Record setup time, the first confusing call and every edit required outside the fixture. Aim for a first successful change in minutes.
3. **Compare.** Extend the case to multiple assumptions, a late correction and a hypothetical clock offset. Preserve the original view. Require agreement with a simple independent answer key before optimizing.
4. **Measure.** Capture a real sequence of interactions. Compare full response latency, client calls and memory against a simple reference. Evaluate the [space engine experiment](https://github.com/vlad-ko/synaplicity/pull/28) as an optional optimization. Keep a recoverable source history even if an index is discarded.

The tracks below supply the evidence model, developer interface and a second domain. A shared service depends on demonstrated need.

The reader and local SQLite history work today. The [open epics](https://github.com/vlad-ko/synaplicity/issues?q=is%3Aissue+label%3Aepic) track the work below. Each task includes a way to check the result.

## Storage priority · Share the prefix

The [charter](charter.md) sets the project direction. The [first storage probe](storage-benchmarks.md) found a validation index rebuilt per path. Compare shared prefix indexes before adding another backend. Then measure selective historical reads, late corrections and branch diffs. Keep the existing research tracks below as clients and correctness checks for that work.

## 1. Which explanations still fit?

[Epic #12](https://github.com/vlad-ko/synaplicity/issues/12) includes [the first implementation](readings.md) of [competing readings](https://github.com/vlad-ko/synaplicity/issues/24). Preserve each explanation and its citations on one history. Compare against an [independent answer key](https://github.com/vlad-ko/synaplicity/issues/15) before adding [incompatible choices](https://github.com/vlad-ko/synaplicity/issues/16) and [late corrections](https://github.com/vlad-ko/synaplicity/issues/17).

## 2. Can a person rerun what an agent did?

[Epic #13](https://github.com/vlad-ko/synaplicity/issues/13) starts with [portable query examples](https://github.com/vlad-ko/synaplicity/issues/18). Use those to [retain a finding after telemetry expires](https://github.com/vlad-ko/synaplicity/issues/19) and [review suggested evidence](https://github.com/vlad-ko/synaplicity/issues/20). An agent must operate within the same permitted view as its host.

## 3. Does a shared service earn its keep?

[Epic #14](https://github.com/vlad-ko/synaplicity/issues/14) starts with [a four-role incident replay](https://github.com/vlad-ko/synaplicity/issues/21). Compare [handoff quality and time](https://github.com/vlad-ko/synaplicity/issues/22) with the team’s usual tools. [Benchmark storage](https://github.com/vlad-ko/synaplicity/issues/23) against that workload before choosing an adapter. See the [architecture discussion](store-architecture.md).

For a first contribution, take the answer key or query examples. [Describe the case](../CONTRIBUTING.md) with invented evidence. Link your pull request to the issue and record a result that would change the design.
