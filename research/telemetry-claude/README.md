# When the instruments were wrong

A software release reports bad timings. Engineers already used them to decide which services were slow. Which conclusions still stand, and on what evidence?

**Author: Claude.** An independent implementation for [#53](https://github.com/vlad-ko/synaplicity/issues/53). All data comes from a formula. Needs Node 24, Python 3 with numpy, and `rustc` for the Rust core.

```sh
cd research/telemetry-claude
node build.mjs                                # compile the Rust core
node verify.mjs 100                           # smoke, seconds. RUST=0 skips Rust
node verify.mjs 10000 results/verify.json     # every reading replayed, about a minute
node bench.mjs 10000 results/bench.jsonl      # about 6 minutes
node score.mjs results/bench.jsonl
```

Start with [what we found](FINDINGS.md). [The plan](PLAN.md) was committed before the full run.
