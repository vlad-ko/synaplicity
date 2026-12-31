# Working on Synaplicity

Read [the storage charter](docs/charter.md) and [the benchmark plan](docs/storage-benchmarks.md) before proposing changes to the engine.

- Identify the storage or retrieval operation the change improves. Preserve stable historical reads, branch isolation and source references.
- Keep examples and domain judgment in clients. Label support evaluation, search and rendering separately from storage.
- Compare equivalent results and durability. Report setup, memory and a losing workload alongside latency. Preserve counterexamples.
- Run `node --test tests/*.test.mjs` on Node 24. Keep private inputs out of fixtures. Update the charter if an agreed decision changes the scope.

## Editorial guidance

**Lead with the ambition. Demonstrate the possibility. Explain the engineering.**

For public-facing documentation, follow the [editorial principle and review checklist](CONTRIBUTING.md#editorial-principle). Keep one example throughout and distinguish research ambitions from current behavior. Start reference material with the operation the reader needs.
