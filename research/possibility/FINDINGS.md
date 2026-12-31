# Three real investigations, replayed

31 December 2026. One shared two-core virtual machine, 7 GB of memory. Timings are single runs unless noted.

## Short answer

1. **The three real cases have tractable structure.** They stay small enough that every counting question took about a tenth of a millisecond. At this size, storage and ordering do not matter.
2. **Listing explanations fails before counting does.** On the AWS case, 39 unknowns, listing every minimal way to break one conclusion took 88 seconds and returned 93,800 answers. Later work holds the same information in a 134-node diagram built in 16 ms, so the list was the problem and not the explanation.
3. **Remembering a good organization pays within one session.** Across 30 successive changes it was 5 to 14 times faster than reorganizing each time, with identical answers. A later test across restarts found that the same rule for revising the order can make things far worse.
4. **Links between investigations set the limit, not their number.** 2,272 unknowns were fine when unlinked. At six links per investigation most runs failed at 1,136.
5. **Only one of six decisions had an established basis when it was made.** An earlier version of this page said four. See the second correction.

## A correction to version 0.1

An independent review found that recording the same rules in a different order changed the answer. A rule that used a conclusion was evaluated before a later rule supporting that conclusion.

The first test suite had a filter, `order_ok()`, that skipped these cases, and the findings did not say so. The brute-force checker contained the same mistake, so it agreed with the wrong answer. Calling it independent was wrong. The constraint solver engine had it right, which would have exposed the bug had the filter not been there.

What changed:

- Support is now defined as a finite proof. Order no longer matters, and conclusions that only cite each other support nothing.
- The filter is gone. Late support and cycles appear in the random cases.
- `oracle.py` is a second checker using a different method: one world at a time, searching backwards for a proof.
- `test_order.py` covers late support, propagation through a chain, withdrawal and restoration of late support, and cycles. All four fail on version 0.1. It also reorders 500 random cases and requires identical answers.
- The old behavior is now one of seven broken engines the tests must catch. Random testing needed 182 cases to find it, which is why the named tests exist.

The fictional incident and the earlier scaling results have no late support, so their answers stand.

## A second correction: outcomes are not reasons

Codex's review of [#44](https://github.com/vlad-ko/synaplicity/pull/44) found that the Cloudflare bypass was judged using its own result. Both were recorded at 13:05, and the replay selected records by time alone. Checking every decision found the same fault in three of six:

| Decision | First reported | Pinned to what came before it | What leaked in |
|---|---|---|---|
| Cloudflare, bypass, 13:05 | established | possible | The recovery the bypass caused |
| AWS, restart lease managers, 04:14 | established | possible | A diagnosis read back from the restart itself |
| Hawaii, first explanation, about 09:13 | established | possible | The explanation, and trust in it |
| AWS, disable failover, 09:36 | established | established | Nothing. Monitoring found the cause at 06:52 |
| Cloudflare, repair KV and roll back the file | possible | possible | Nothing |

A decision now reads the revision just before it. A record that reports the result of an action names that action in `learned_from` and must come after it, or the case will not load. Where the source gives one time for both, their order is an assumption and is marked. [`test_replay.py`](test_replay.py) adds decisive records at each decision's own minute and requires the answer not to move. The original logic fails it.

"Possible" does not mean the decision was wrong. The bypass was a reasonable way to find out.

## The three cases

| Case | Why it was chosen | Unknowns | Evidence: documented / inferred / assumed |
|---|---|---:|---|
| [AWS us-east-1, October 2025](https://aws.amazon.com/message/101925/) | Cascading dependencies | 39 | 18 / 12 / 16 |
| [Cloudflare, November 2025](https://blog.cloudflare.com/18-november-2025-outage/) | Wrong early theories, then a rollback | 20 | 11 / 3 / 11 |
| [Hawaii false alert, January 2018](https://docs.fcc.gov/public/attachments/DOC-348923A2.pdf) | Conflicting accounts | 15 | 14 / 0 / 8 |

**AWS.** DNS as the cause is established at 00:38 from documented facts alone. The load balancer cause is established at 06:52, also from documented facts alone. The full chain from DNS to load balancers is only established with the published report, and it needs both assumptions and inferences.

**Cloudflare.** None of the three decisions had an established basis. Work on Workers KV began on a theory that stayed possible until the bypass ruled it out. The bypass is what established the proxy as the common cause. At the 13:37 rollback the file was identified, but other causes stayed open until traffic recovered at 14:30. The store reports the basis, not the judgment.

**Hawaii.** Between the first explanation and the reports of 30 January, "wrong button" is established in the public view and only possible in the investigators' view. **That difference comes from an assumption in the encoding.** The public view assumes people took the official account at face value. No source says so.

| Moment | Records used | Public | Investigators |
|---|---|---|---|
| 09:40, 13 January | as recorded | established | possible |
| 09:40, 13 January | without the assumed trust | possible | possible |
| 15 January | as recorded | established | possible |
| 15 January | without the assumed trust | possible | possible |
| 15 January | without the officer's statement | established | possible |

An earlier version of this page implied that the officer's written statement caused the difference. It does not. The difference is there before the statement exists and survives its removal. What the sources do document is that officials gave one explanation and that later reports contradicted it.

The FCC could not interview the officer, so after its January presentation "believed it was real" is possible, not established. It becomes established with the April report.

**Estimated times.** Every record is marked `sourced` or `estimated`. Thirteen documented facts carry an estimated disclosure time: 2 for AWS, 6 for Cloudflare and 5 for Hawaii. All records added by the encoder are estimated.

## Structure and ordering

Treewidth measures how tangled a case is. The upper bounds are 5, 5 and 4 for the real cases, which is low.

| Moment | Hand order | Learned | Arbitrary, 20 tries (min / median / max) |
|---|---:|---:|---|
| AWS, 05:30 | 32 | 36 | 41 / 54 / 78 |
| Cloudflare, 13:05 | 46 | 26 | 32 / 48.5 / 95 |
| Cloudflare, 13:37 | 29 | 23 | 31 / 61.5 / 97 |
| Hawaii, 30 January | 21 | 26 | 24 / 31.5 / 39 |

Numbers are diagram nodes. Compiling took about 0.3 ms and choosing an order took 18 to 29 ms, so for a single small case learning an order costs far more than it saves. A correction took about 0.1 to 0.2 ms.

## Many linked investigations

Copies of the three cases joined by random links. **The links are invented**, so this shows how cost grows, not how real investigations connect. Limit 20 seconds, two seeds.

| Links per investigation | Largest size where every seed finished | First failure |
|---|---|---|
| 0 | 2,272 unknowns, hand or learned order | none reached |
| 2 | 2,272 by hand, 1,136 learned | learned order at 2,272 |
| 6 | 568 | 1,136, most runs |

An arbitrary order failed at 284 unknowns even with no links. Compiling once with a switch per record, which looked good on the service graph, timed out at 568 linked unknowns.

**When time runs out.** At 2,272 unknowns with six links, the solver still gave the exact verdict in 2 ms and fixed the value of 1,853 unknowns within about a second. The count becomes a floor, "at least 1,139", which is true and nearly useless. An honest partial answer is therefore: the verdict, what is already settled, and no count.

## The cost of adapting

Thirty changes in a row, each answered. Every strategy except the hand order starts from an arbitrary arrival order. All five gave identical answers. Total seconds, including adaptation:

| Workload | Hand order | Learn once | Remember, reorganize when degraded | Reorganize every time | Relearn every time |
|---|---:|---:|---:|---:|---:|
| 568 unknowns, 2 links, seed 0 | 2.0 | 2.4 | 2.9 | 39.7 | 12.1 |
| 568 unknowns, 2 links, seed 1 | 1.8 | 1.9 | 3.4 | 37.3 | 11.2 |
| 284 unknowns, 6 links, seed 0 | 0.6 | 1.1 | 0.8 | 6.4 | 5.7 |
| 284 unknowns, 6 links, seed 1 | 0.7 | 0.8 | 1.1 | 5.4 | 5.6 |
| Service graph, 240 unknowns | 0.6 | 1.0 | 0.9 | 5.8 | 4.4 |

Remembering beats starting over every time. It does not beat a good order learned once from the records: that won three of five. A hand-made order won all five. The improved learner also repaired the failure reported in version 0.1: on the 240-unknown service graph it needs 736 to 1,029 nodes, against 576,554 for the first attempt.

One trap: the smallest final structure was not always the cheapest to use, because intermediate steps can be larger than the result.

This supports a narrow form of the neuroplasticity idea. Organization can be learned, kept and revised without changing an answer. Learning it from which questions are asked was not tested.

## Questions this makes practical

An investigator could work these out by hand for one moment. Keeping them current as facts arrive and fall is the hard part.

- **Was this decision's basis established, or only possible, when it was made?** Getting this right needs the revision, not just the time.
- **Which observation could settle it?** At 12:00 in the Cloudflare case, learning that the status page had been attacked would have established the attack theory. None of the four observations tested could have ruled it out.
- **Which conclusions rest on documented facts, and which on our own assumptions?**
- **What did one group know that another did not, and which record explains it?**
- **What is a conclusion's weakest point?** The full AWS chain falls if any one of five records does. The load balancer conclusion survives losing any single record.

We found no evidence yet that investigators would do this encoding themselves. That is the largest open question.

## What this suggests next

1. Keep explanations as a diagram and show the smallest breaker, not the full list.
2. Represent who knew what. A single clock forced the Hawaii case to enter shared records twice.
3. Keep the learned organization across restarts and measure it. This is the first concrete requirement found here for something durable beyond the log. SQLite could hold it.
4. Test it as a store: concurrent agents, long-lived forks and crash recovery. None of that was tested, so the storage architecture stays open.

[PR #28](https://github.com/vlad-ko/synaplicity/pull/28) already stores a versioned decision diagram in SQLite and names fixed ordering as its weakness. The ordering results here bear directly on it.

## Limits

- One person's encoding, with hindsight. Choosing which unknowns to list is already influenced by knowing the ending. Each list of causes includes an "unlisted" option to reduce that.
- Some disclosure times are estimated because the sources give none. They are marked in the case files.
- These cases use real incidents. The [contribution guide](../../CONTRIBUTING.md) asks for invented records, so they need the maintainer's decision before merging.
- The AWS and Cloudflare accounts were written by the companies involved.
- The sources were read as extracted summaries, not checked line by line against the originals.
- Three cases cannot show what most investigations look like.

## Earlier results

The first round compared these engines with ProvSQL on generated workloads and the OpenTelemetry demo's service graph. It ran on version 0.1. Those workloads contain no rule that uses another conclusion, so the fix does not affect them. Raw data is in [`results/`](results/scaling.txt).
