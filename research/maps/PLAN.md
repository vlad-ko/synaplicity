# R10 · Can a translation change while the reports stay fixed?

January 1, 2027. Follow [R9](https://github.com/vlad-ko/synaplicity/pull/80). Freeze before implementing or scoring. Independent of concurrent studies.

A report constrains an integer difference. A named mapping adds constraints on a separate branch. The question asks whether another difference lies in an inclusive interval. Classify each branch as yes, no, open or conflict by checking possible assignments. Preserve every branch. If only some conflict, signal a mapping dispute. Do not silently drop them. If surviving branches disagree, keep the answer open. Distinguish retracting one hypothesis from retracting the only link to the shared coordinate system. Neither changes a report.

* Test the six hand cases below against their expected branch results. In every case compare a view after removing the translation constraints and then restoring them.
* Generate 300 small systems (three seeds, 100 each, seeds from first three groups of eight hex digits of this commit). Three variables bounded 0..4, three alternative offsets -1,0,1. Include satisfiable and inconsistent inputs. Require agreement with enumerating all 125 assignments and with Z3 for every branch and detached view. Record any incorrect definitive answers from assuming offset zero. Test collapsing all offsets to the outermost range. Predict at least one hand case loses a definite answer that way.
* Test the equality question for two variables with 2, 31, 365 and 1,000,000,000 admissible dates each. Require constant relation count. Compare with direct interval arithmetic and Z3. Also test a chain of 10, 100 and 1,000 steps in both input orders. Include setup in timings, report median of three after warm-up. No speed threshold. Predict that simple arithmetic wins on independent dates and the graph approach can lose on adverse order. Budget 120 seconds per run.
* Stop short of recommending a new primitive if simpler methods tie. This test assumes trusted units and supplied alternatives. It does not discover what a name means.

Hand cases in cases.json. Each row is a title, reports, named mappings, question, expected branch answers and detached answer. A tuple [x,y,l,h] means l <= x-y <= h. The symbol zero is the reference point. Integer ticks have meaning only within each scene.
