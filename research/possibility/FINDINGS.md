# Three real investigations, replayed

31 December 2026. One shared two-core virtual machine, 7 GB of memory. Timings are single runs unless noted.

## Short answer

1. **The three real cases have tractable structure.** They stay small enough that every counting question took about a tenth of a millisecond. At this size, storage and ordering do not matter.
2. **Explanations fail before counting does.** On the AWS case, 39 unknowns, listing every minimal way to break one conclusion took 88 seconds and returned 93,800 answers.
3. **Remembering a good organization pays.** Across 30 successive changes it was 5 to 14 times faster than reorganizing each time, with identical answers.
4. **Links between investigations set the limit, not their number.** 2,272 unknowns were fine when unlinked. At six links per investigation most runs failed at 1,136.
5. **The useful result is about time.** The replay shows which decisions had an established basis when they were made.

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

## The three cases

| Case | Why it was chosen | Unknowns | Evidence: documented / inferred / assumed |
|---|---|---:|---|
| [AWS us-east-1, October 2025](https://aws.amazon.com/message/101925/) | Cascading dependencies | 39 | 18 / 12 / 16 |
| [Cloudflare, November 2025](https://blog.cloudflare.com/18-november-2025-outage/) | Wrong early theories, then a rollback | 20 | 11 / 3 / 11 |
| [Hawaii false alert, January 2018](https://docs.fcc.gov/public/attachments/DOC-348923A2.pdf) | Conflicting accounts | 15 | 14 / 0 / 8 |

**AWS.** DNS as the cause is established at 00:38 from documented facts alone. The load balancer cause is established at 06:52, also from documented facts alone. The full chain from DNS to load balancers is only established with the published report, and it needs both assumptions and inferences.

**Cloudflare.** Work on Workers KV began on a theory that was possible and never established. The 13:05 bypass had an established basis. The 13:37 rollback did not: the file was identified, but other causes were still open until traffic recovered at 14:30. Acting on it may still have been right. The store reports the basis, not the judgment.

**Hawaii.** From 15 to 30 January, "wrong button" was established for the public and only possible for investigators, who by then held the officer's written statement. The difference comes down to either of two records: the governor's account, or the public's trust in it. The FCC could not interview the officer, so after its January presentation "believed it was real" is possible, not established. It becomes established with the April report.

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

- **Was this decision's basis established, or only possible, when it was made?**
- **Which observation could settle it?** At 12:00 in the Cloudflare case, learning that the status page had been attacked would have established the attack theory. None of the four observations tested could have ruled it out.
- **Which conclusions rest on documented facts, and which on our own assumptions?**
- **What did one group know that another did not, and which record explains it?**
- **What is a conclusion's weakest point?** The full AWS chain falls if any one of five records does. The load balancer conclusion survives losing any single record.

We found no evidence yet that investigators would do this encoding themselves. That is the largest open question.

## What this suggests next

1. Return a few useful explanations, not all of them. Smallest first, or grouped by source.
2. Represent who knew what. A single clock forced the Hawaii case to enter shared records twice.
3. Keep the learned organization across restarts and measure it. This is the first concrete requirement found here for something durable beyond the log. SQLite could hold it.
4. Test it as a store: concurrent agents, long-lived forks and crash recovery. None of that was tested, so the storage architecture stays open.

[PR #28](https://github.com/vlad-ko/synaplicity/pull/28) already stores a versioned decision diagram in SQLite and names fixed ordering as its weakness. The ordering results here bear directly on it.

## Limits

- One person's encoding, with hindsight. Choosing which unknowns to list is already influenced by knowing the ending. Each list of causes includes an "unlisted" option to reduce that.
- Some times are assumed because the sources give none. They are marked in the case files.
- The AWS and Cloudflare accounts were written by the companies involved.
- The sources were read as extracted summaries, not checked line by line against the originals.
- Three cases cannot show what most investigations look like.

## Earlier results

The first round compared these engines with ProvSQL on generated workloads and the OpenTelemetry demo's service graph. It ran on version 0.1. Those workloads contain no rule that uses another conclusion, so the fix does not affect them. Raw data is in [`results/`](results/scaling.txt).
