# Reconstruct a rollback

[All guides](README.md) · [Previous example](walkthrough.md)

At 10:05 the incident commander rolled back a deployment. A trace shows a timeout at 10:03. The trace reached the team at 10:07, two minutes after the decision.

Could the team have supported the same conclusion at 10:05 if the monitor was unreliable?

In the [station case](walkthrough.md), several devices repeated one clock. Here the pager repeats what the monitor reported. We can use the same technique to set the common source aside. This time we also change the cutoff for what the team knew.

## Try the rollback

Use Node.js 24 from the repository root. These queries run on a fictional incident and need no dependencies.

~~~sh
node query.mjs --pretty "FIRST SUPPORT FOR timeouts IN incident ON main AS OF 5"
node query.mjs --pretty "FIRST SUPPORT FOR timeouts IN incident ON main AS OF 5 WITHOUT probe"
node query.mjs --pretty "FIRST SUPPORT FOR timeouts IN incident ON main AS OF 7 WITHOUT probe"
~~~

Read `firstAt` in each JSON reply. Time runs in minutes from 10:00.

| What you allow | First support for a timeout |
| --- | --- |
| Everything on file at rollback | 1. The monitor reported it at 10:01. |
| Same cutoff, with the probe set aside | `null`. The pager repeated the monitor. |
| Two minutes later, still without the probe | 7. The independent trace has arrived. |

The timeout occurred at minute 3. Independent evidence first became available at minute 7. The incident commander made the decision between those two events. To know whether the commander actually read the alert, we would need an additional record.

## Why keep the alternatives?

We first ran into the problem while working on [Unspoken Geometry](https://github.com/vlad-ko/unspoken-geometry). A sentence can make perfect sense once you know what somebody meant six turns later. We wanted to keep the first reading available. An investigator trying two settings of a camera clock needs much the same thing.

Try the [camera example](witness.md). A witness puts the van at the exit around 20:58. The camera reads 21:02. If the clock ran four minutes fast, the times agree. Set the interview aside and you can still correct the clock under that assumption. You’ve lost the comparison.

~~~sh
node query.mjs --pretty "IMPACT w1 IN depot ON fast-clock AS OF 45"
~~~

## What we borrowed

[Benjelloun and colleagues](https://doi.org/10.1007/s00778-007-0080-z) showed how a database can represent uncertain alternatives together with the origins of its answers. [Johan de Kleer](https://doi.org/10.1016/0004-3702(86)90080-9) described how to keep track of the sets of assumptions that justify a conclusion.

The rollback combines these ideas in one question. Without that source, how early could we have supported this claim? The answer includes the records a reviewer can check. The [research notes](research.md) explain the limits of our implementation.

## Use it in an application

The prototype reads one permitted revision at a time. The host supplies the evidence, access policy and rules. A person at the command line and an AI client can ask the same question. Neither can change the record through a query.

- [Query guide](queries.md) covers the text language, JSON requests and example results.
- [Host contract](host.md) explains how to supply your own records. The [tool descriptor](../src/tool.mjs) includes the input and output schemas.
- [Local history](history.md) saves both clock settings in SQLite and reopens them in a fresh process. A shared service remains a [design proposal](store-architecture.md).
- [Storage design](design.md) explains revisions. [Dialogue examples](fixtures.md) exercise the same questions outside incident review.

Run `node --test tests/*.test.mjs research/*.test.mjs` to check the examples. See [Contributing](../CONTRIBUTING.md) to add a case.
