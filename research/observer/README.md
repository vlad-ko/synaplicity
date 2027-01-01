# Who knows what we changed?

Mara learns that the porch light means tea. Does Kit know that Mara knows the custom? In the toy conversation in [#60](https://github.com/vlad-ko/synaplicity/pull/60), the minimum depends on who can observe the intervention.

My first pass matched 57 of 58 hand labels. In c15 I fixed the amount of disclosure across every world Kit could imagine. That made telling Mara privately sufficient (1). When only the analyst knows the amount, Kit also has to witness the disclosure (2). I checked the reference semantics after the mismatch and retained both readings. The second matches all 58 labels. This difference concerns the amount of an intervention. Both variants still share the model rules.

## Reproduce

From the repository root with Python 3.12 and the pinned #60 commit available locally, use an empty temporary directory. The checker reads only the four JSON files.

```sh
tmp=$(mktemp -d)
git fetch origin refs/pull/60/head
git archive 6e2fd00c48b6cb162f399ca0502225cee17311e0 research/common/domains | tar -x -C "$tmp"
python3 research/observer/replay.py "$tmp/research/common/domains" "$tmp/extra"
```

Compare with [the recorded output](results.txt). The optional second argument writes four modified fixtures for a second engine to check. Each contains three questions. The checker enumerates every assignment and compares observation histories. It implements the subset used by these files, in their declared rule order. It is an informed check against hand labels, not a rerun of the solver, timings or memory experiments.

## What could overturn a conclusion?

For each question I deliberately introduced one Boolean possibility and a rule for its effect. I preserved the named observations. Both answers then had a witness. Adding a synthetic check that excludes the new factor restored the original result. A cutoff just before the check kept the answer open.

| ID | Original necessity under the toy model | Alternative the model allowed me to add |
|---|---|---|
| w4 | Two independent origins | The separate display takes the same upstream feed. This question concerns origins only. The original w5 already leaves the threat open. |
| s4 | The release was bad | Background load can also trigger the probe. |
| c11 | Mara heard the custom | Another reason could bring her to the house. |
| j2 | The modeled sweep succeeds | An unmodeled obstruction blocks it. This is a deliberately weak control that directly vetoes the outcome. |

The four cases were selected to break. They measure neither frequency nor the smallest possible edit. A free veto can overturn almost anything. For the next test, specify permissible alternative causes in advance, forbid rewriting the target directly and include claims that should survive. Return the changed assumption, the counterexample and the additional observation that would distinguish it. If no candidate works, name the scope of the search. These are offline fictional examples.

See [#58](https://github.com/vlad-ko/synaplicity/issues/58) for the cross-domain comparison.
