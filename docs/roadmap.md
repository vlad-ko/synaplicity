# Synaplicity roadmap

[All guides](README.md) · [Storage charter](charter.md)

We want developers to explore many possible histories without rebuilding the storage machinery for each application. Our first test is a decision made under uncertainty. Follow a report back to its source, correct it and find which explanations still hold. Then change the domain and see which parts of the engine transfer.

The [research thesis](charter.md#research-thesis) connects these experiments to native execution, shared data structures and adaptive retrieval. A dedicated storage format remains an open question.

The [telemetry experiment](../research/telemetry/README.md) follows a correction from 100 million synthetic readings to the incident reports that lose support. The next test is how quickly the engine can return just the changes.

## Where we are

The portable engine can branch from a saved revision, compare histories, record source withdrawals and reopen a local SQLite file. [Unspoken Geometry](https://github.com/vlad-ko/unspoken-geometry) uses the portable modules to explore a fictional investigation. The browser reconstructs its case from code. It does not run the native experiments or require a database server.

The first storage measurements exposed a cost we could remove. Every new branch rebuilt an index of the records it inherited. Branches [now share the earlier index](storage-benchmarks.md#shared-branch-indexes). That made wide histories cheaper while leaving a different problem for deep ones. Repeated reads of distant records can still cross many branches.

## Choosing how to answer a query

The next experiment starts with a correction to a report. A summary may answer a familiar question cheaply. A new question can depend on information the summary discarded. Rebuilding it could cost more than giving the whole task to an incremental solver.

Test a selector against always using the solver for verdicts. Use a shared tree for counts where appropriate. Compare counts, minimal explanations and historical reads separately against methods that return the same result. A timeout must remain visible, even when a fallback succeeds.

- Freeze the selection rule before the evaluation. Reserve unseen streams with changing questions, corrections, restorations, new rules and both sparse and tangled dependencies.
- Check current and historical answers against independent replay after reopening. Include a small exhaustive case and a workload where the selector loses.
- Charge setup, learning, switching, failed work and fallback. Report total elapsed time, median and tail latency, peak memory and stored bytes. Time retrieval, dependency evaluation and output construction separately.
- Keep the simpler default if switching fails to improve complete workloads within the same resource budget. Record which workloads justify another trial.

[Compare the research and counterexamples](https://github.com/vlad-ko/synaplicity/issues/46). A faster in-memory path leaves the physical storage question open.

## What would justify the next investment?

### Can a developer reuse the model?

Ask a developer to replace the station clock with an incident monitor. Record how long it takes to reproduce a late correction, the first confusing call and any changes needed outside the case data. Compare with a small SQL implementation that preserves earlier answers and permissions. If the simpler approach works as well, identify the specific behavior worth keeping in Synaplicity.

### When does a prepared index pay for itself?

The [growing history experiment](native-growth.md) compares repeated reads between corrections. The relative cost changes with the workload. Repeat it with an incremental JavaScript index using the same encoding as C++, then vary branch depth, distinct keys and record sizes. Include the cost of preparing and updating the index.

### What would justify a new storage format?

Keep SQLite as the durable reference. A candidate must preserve saved revisions and isolation after reopening. Test interrupted writes, recovery time, migration and total memory before considering a new default. A fast in-memory lookup answers only part of that question. The [native report](native.md#promotion-criteria) describes the remaining work.

## Related investigations

The following issues track additional use cases. Each should expose a specific gap in the current implementation.

### 1. Which explanations still fit?

[Epic #12](https://github.com/vlad-ko/synaplicity/issues/12) includes [the first implementation](readings.md) of [competing readings](https://github.com/vlad-ko/synaplicity/issues/24). Preserve each explanation and its citations on one history. Compare against an [independent answer key](https://github.com/vlad-ko/synaplicity/issues/15) before extending support for [incompatible choices](https://github.com/vlad-ko/synaplicity/issues/16) and [late corrections to interpretations](https://github.com/vlad-ko/synaplicity/issues/17).

### 2. Can a person rerun what an agent did?

[Epic #13](https://github.com/vlad-ko/synaplicity/issues/13) starts with [portable query examples](https://github.com/vlad-ko/synaplicity/issues/18). Use those to [retain a finding after telemetry expires](https://github.com/vlad-ko/synaplicity/issues/19) and [review suggested evidence](https://github.com/vlad-ko/synaplicity/issues/20). An agent must operate within the same permitted view as its host.

### 3. Does a shared service earn its keep?

[Epic #14](https://github.com/vlad-ko/synaplicity/issues/14) starts with [a four-role incident replay](https://github.com/vlad-ko/synaplicity/issues/21). Compare [handoff quality and time](https://github.com/vlad-ko/synaplicity/issues/22) with the team’s usual tools. [Benchmark storage](https://github.com/vlad-ko/synaplicity/issues/23) against that workload before choosing an adapter. See the [architecture discussion](store-architecture.md).

For a first contribution, take the answer key or query examples. [Describe the case](../CONTRIBUTING.md) with invented evidence. Link your pull request to the issue and record a result that would change the design.
