# E1 · Can an evidence selector preserve an answer?

January 1, 2027. Synthetic research for #62 following #67 and #68. A recent window may be fast yet miss an old deciding fact. Conversely, a complete scan can spend most of its time on unrelated facts. Compare against both. This is a public generator with unseen seeds. Its structure is visible.

## Contract

Run `python trial.py generate 42` in an empty directory with the scripts. Use Python 3.12 for comparable generation. Read `events.db` and `queries.json` only. Answer the 100 questions in order as a JSON array of strings in `answers.json`. Preserve the original database. Use a separate copy or sidecar for indexes.

- Each question is [tenant, as-of day, observer, target]. Start from every record in that tenant with known <= as-of and audience zero or the observer. The occurrence day alone never expires a fact. Each ID starts active. The latest applicable revision by known day sets its activity at that time, including restorations. No evidence or inference crosses tenants. Treat each question independently even when reusing work.
- Positive numbers name Boolean propositions local to the tenant. A row (0,b) asserts b. A row (a,0) forbids a. A row with both positive means a implies b. All visible active rows hold simultaneously. No closed-world assumption.
- Return `conflict` if no assignment fits the tenant, even for a disconnected contradiction. Otherwise return `must` if every assignment makes the target true, `ruled out` if none does, or `open` if both are possible. This is an experimental query convention. A conflict flag need not disclose any hidden evidence.

## Score after freezing

Practice seed 42 has 1,000,000 rows over 1,825 days and ten tenants. Freeze the selector, runner, limits and baseline in Git. Post the commit on #62 with the marker **E1 freeze**. Use the numeric GitHub comment ID of the first such freeze by the selector author as seed S. Generate S, S+1 and S+2 in fresh directories. Record Python version and input digests. No retries for a friendlier seed. Use only rows, rules and the current query, never the generator layout, oracle outputs or future questions.

Run `python trial.py check` after saving predictions. It compares queue and repeated-scan closures, which share a filter. For a separate SQL check, copy the original database and questions to another directory and run `python cross.py` there, then `python trial.py check`. The SQL script creates an answer file exclusively. Keep it away from candidate runs.

Require 300/300 correct including repeats, zero missing answers and no out-of-scope reads exposed to the caller. Record any abstention separately from logical uncertainty. Use a 5 minute and 2 GiB budget per candidate per seed. Compare a complete baseline on the same host. Report index build, peak memory, rows examined and selected, median, p95, worst and total including setup. Keep cold and warm costs separate. Save first failures and a minimized example before repairs. No speed threshold or product decision. An always-scan control can pass correctness. Query plans and source traces need separate review to assess selection and isolation.

## Practice record

Python 3.12.16. The full reference found 39 must, 37 conflict, 13 ruled out and 11 open. A deliberately lossy last-365-days filter missed 89/100. This adversarial mix exaggerates the risk by design. It cannot estimate production error rates. Example: yesterday’s rule implies B from A, and an older assertion supplies A. Dropping that assertion changes must to open. A later withdrawal should change the later view only.

The pilot covers simple implications, complete inputs and a single observer filter. It does not cover arbitrary rules, source outages, incomplete partitions or genuine enterprise distributions. Next, remove a required partition and check whether the caller can distinguish incomplete retrieval from an open answer.
