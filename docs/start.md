# Reconstruct a rollback

Prefer a visual introduction? [Open the investigation](../README.md#what-if-one-of-them-lied). The incident below uses the same engine from a terminal.

We rolled back at 10:05. The trace shows a timeout at 10:03. Seems reasonable.

When did we get the trace?

At 10:07.

Synaplicity is a small library for keeping the evidence behind a decision. You can go back to the point where somebody had to make the call, set a disputed source aside and see which conclusions still hold up. The original record stays intact.

A perfectly accurate timeline just gave us two minutes of hindsight.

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

The last query changes what we can say about the incident. It tells us nothing about whether the person who ordered the rollback read the alert. For that we would need a different record.

## Why keep the alternatives?

We first ran into the problem while working on [Unspoken Geometry](https://github.com/vlad-ko/unspoken-geometry). A sentence can make perfect sense once you know what somebody meant six turns later. We wanted to keep the first reading available. An investigator trying two settings of a camera clock needs much the same thing.

Try the [camera example](witness.md). A witness puts the van at the exit around 20:58. The camera reads 21:02. If the clock ran four minutes fast, the times agree. Set the interview aside and you can still correct the clock under that assumption. You’ve lost the comparison.

~~~sh
node query.mjs --pretty "IMPACT w1 IN depot ON fast-clock AS OF 45"
~~~

## What we borrowed

[Benjelloun and colleagues](https://doi.org/10.1007/s00778-007-0080-z) showed how a database can represent uncertain alternatives together with the origins of its answers. [Johan de Kleer](https://doi.org/10.1016/0004-3702(86)90080-9) described how to keep track of the sets of assumptions that justify a conclusion.

The part we kept missing in a review was a way to ask, in the same query, “Without that source, how early could we have made this claim?” The answer should come back with the records you can check. The [research notes](research.md) explain the limits of our implementation.

## Use it in an application

The prototype reads one permitted revision at a time. The host supplies the evidence, access policy and rules. A person at the command line and an AI client can ask the same question. Neither can change the record through a query.

- [Query guide](queries.md) covers the text language, JSON requests and example results.
- [Host contract](host.md) explains how to supply your own records. The [tool descriptor](../src/tool.mjs) includes the input and output schemas.
- [Local history](history.md) saves both clock settings in SQLite and reopens them in a fresh process. A shared service remains a [design proposal](store-architecture.md).
- [Storage design](design.md) explains revisions. [Dialogue examples](fixtures.md) exercise the same questions outside incident review.

Run `node --test tests/*.test.mjs research/*.test.mjs` to check the examples. See [Contributing](../CONTRIBUTING.md) to add a case.
