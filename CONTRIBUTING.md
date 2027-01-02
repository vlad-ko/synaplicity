# Contributing to Synaplicity

Record each research trial in the [experiment register](research/EXPERIMENTS.md), including failed assumptions, stopped runs and follow-ups that use a different question. Keep original measurements accessible.

Make the first example easy to run and easy to change. A developer should be able to replace the data without editing the engine. [Case 01](examples/platform/case.mjs) is the first showcase. Keep suspects, alibis and other domain rules in the example.

For a query change, show a familiar request, its structured equivalent when supported, and one invalid input. Distinguish a temporary assumption from a saved correction. Check the original answer after each comparison. For a speed claim, report the workload, baseline, latency distribution and storage settings. Measure the whole interaction as well as the individual call.

Start with a claim that could lose a reason. Describe the smallest change that would make it questionable. Show one conclusion that survives the same change. The [witness exercise](docs/witness.md) is an example.

Use invented records for examples and routine tests. Keep private case files, personal notes and credentials out of commits and issues. For a new rule, give its inputs, time units, scope and version. Include an earlier view and one incompatible set of assumptions. Reproduce the answer after replay. A result that still needs a person to interpret it can say so.

## Replaying a published incident

Under `research/`, a public incident can test a question an invented example might miss. Use published accounts that readers can check. Link the primary reports, identify the relevant passage or timeline entry for disputed claims and describe the events in your own words. Use roles and omit unnecessary personal details. Public availability alone does not grant permission to redistribute source material.

Separate documented observations, inferences and modeling assumptions. Flag estimated times even when the event itself is documented. Apply the replay checks below and show how the answer changes when a disputed assumption is removed. A replay describes what follows from the encoded evidence. Avoid claims about what a person believed or what a tool would have prevented unless independently established.

## Reviewing a decision replay

- Show the exact revision available at the decision and the first revision containing its outcome. Try giving both the same timestamp. If the order is unknown, say so.
- Label what the record says, what the author inferred and what the example assumes. Mark estimated disclosure times separately. Remove each decisive assumption and report whether the conclusion survives.
- Include a copied report and a separate source. Show what happens if the shared origin is withdrawn and later restored. Distinct IDs alone cannot establish independence.
- If the example flags an issue, include both a false alarm and a genuine event that waiting for more evidence could miss. Keep the decision rule in the application.

See [Reconstruct a rollback](docs/start.md) for an example.

## What belongs in a storage change

Read the [charter](docs/charter.md). Name the read or mutation that changes, give an independent expected history and show how to reproduce it after reopening. For performance work, include the [workload](docs/storage-benchmarks.md), a simple alternative, a case that can lose, setup costs and a rejection criterion. Keep computation, visualization and storage timings separate. Record any proposed change of scope in the charter.

## Editorial principle

**Lead with the ambition. Demonstrate the possibility. Explain the engineering.**

Use this order for the README, project introductions and new feature guides. Follow one example from the opening question through the explanation.

1. **Ambition.** Start with the problem a developer wants to solve. How can an application revise a connection without losing the evidence behind the earlier answer?
2. **Possibility.** Show one change the reader can try. In the [walkthrough](docs/walkthrough.md), a studio withdraws a report. The reader can still revisit the original alibi.
3. **Engineering.** Trace that result to the saved revision, the withdrawal and the application’s query. Introduce the runtime and storage options when the reader needs to run or save the example.

Keep the distinction between research goals and working behavior explicit. If the application supplies a relationship, say so. A research goal such as learning connections from experience should never read like a shipped feature. For reference pages and troubleshooting, lead with the operation or symptom.

Before publishing, check three things.

- Can a newcomer explain why this matters after reading the opening?
- Can they reproduce the example and tell what changed and what stayed the same?
- Can they distinguish what works today from what we hope to build?

## Writing a procedure

Explain the consequence first. “Changing the clock moves every frame in this interval.” Then state where to run the example and what the reader will see. If the result can be mistaken for something else, put the distinction next to it.

> The adjusted time is 20:58. If the comparison still says “same” after the interview is set aside, check the premises of the comparison. It needs both times.

Use the verb that describes the operation. “Set aside” preserves the record. “Delete” would promise something else. Keep jokes out of diagnostics. Label a proposal before showing its syntax. Use uncertainty when the evidence warrants it, and give a direct instruction when the action is known.

The [FreeBSD 11.0 Handbook, section 17.2](https://docs-archive.freebsd.org/doc/11.0-RELEASE/usr/local/share/doc/freebsd/en_US.ISO8859-1/books/handbook/disks-adding.html) works through one device by name. Follow one record in the same way. See also chapter 14 of the [archived Documentation Project Primer](https://archive.freebsd.org/old-docs/en_US.ISO8859-1/books/fdp-primer/book.pdf).

## Recording a research decision

When a finding changes a recommendation, add a dated entry to the [decision history](CHANGELOG.md) in the same review. For a longer investigation, link a dated retrospective under [research](research/README.md). Use the date of the decision. Give the tested revision and distinguish proposed work, merged behavior and released versions.

- **Decision and scope.** What changed for a developer? Who still has to decide? Mark a proposal as open until it is accepted.
- **Evidence.** Link the frozen criteria, inputs, implementation, commands, raw results and strongest fair comparison. Identify any results seen before the test. Keep held-out inputs private until the agreed freeze.
- **Correction.** Keep the earlier result in context. Link forward from the earlier page and back from the correction. Explain which conclusions survive. Label follow-up tuning separately.
- **Transfer and next test.** Name a second domain, the counterexample, the next owner or open invitation and what evidence would reopen the decision.

Update the charter for changes to the contract, the roadmap for priorities and the README for user-visible behavior. A routine patch does not need a retrospective.

## Before opening a draft

Run each documented example from the stated revision. Compare the output with the page. Check relative links in the rendered Markdown. Cite the section of a paper that informed the design and give a case where the idea would fail. Keep domain rules in the example. Another application must be able to omit it.

## Licensing and research credit

Submit work you have the right to contribute under the [Apache License 2.0](LICENSE). Identify any third-party material, its source and its license so reviewers can check compatibility and preserve the required notices. Keep the [project attribution](NOTICE) and applicable [shared-code notices](THIRD_PARTY_NOTICES.md) with redistributions.

For a research result, include the exact revision, workload and comparison. [Citation metadata](CITATION.cff) is available for publications.
