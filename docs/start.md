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

## What if the trace and the rollback share a timestamp?

Imagine the incident log rounds both entries to 10:05. The team commits its decision in revision 12. The trace arrives in revision 13. Filtering today's log to 10:05 would include both. To replay the decision, open revision 12 and apply the original time cutoff and visibility rules there. If the log stored both in one batch with no record of their order, the timestamp alone cannot settle which came first.

## Two reports, one observation

Suppose an agent copies the monitor's outage report into a second channel. The incident commander sees two messages. If the application records the copy's origin, a reviewer can follow both messages back to the monitor. If two monitors secretly depend on the same failing upstream service, even two distinct source IDs can mislead.

We tested the first case with seven records. Two monitors report an outage. An agent copies the first report. A training message and a conflicting live report arrive. The first monitor's report is withdrawn and later restored. We tried all 630 orders in which the first report precedes both its copy and its withdrawal, and the withdrawal precedes restoration. All seven records shared one timestamp. We ignored training messages, treated a conflict as a veto and counted the copy only while its source was active.

Across 4,410 snapshots, counting the copy as a second source produced 144 extra confirmations under a fictional rule requiring two active origins and no conflict. Each history contributed seven snapshots, so repeated prefixes count more than once. The application supplied the rule and the origin links. Synaplicity preserved the revisions and resolved withdrawals. A separate checker reconstructed the expected answers from each sequence.

To check the count independently, run this small enumeration with Node.js 24. It computes the expected differences directly from the event order. The letters stand for the first and second reports (`A`, `B`), copy (`C`), drill (`D`), conflict (`N`), withdrawal (`W`) and restoration (`R`).

~~~sh
node --input-type=module <<'JS'
let histories = 0, extra = 0;
function visit(order, remaining) {
  if (!remaining.length) {
    histories++;
    for (let i = 1; i <= order.length; i++) {
      const seen = id => order.slice(0, i).includes(id);
      const active = seen('A') && (!seen('W') || seen('R'));
      if (active && seen('C') && !seen('B') && !seen('N')) extra++;
    }
    return;
  }
  for (const id of remaining) {
    if ('CW'.includes(id) && !order.includes('A')) continue;
    if (id === 'R' && !order.includes('W')) continue;
    visit(order + id, remaining.replace(id, ''));
  }
}
visit('', 'ABCDNWR');
console.log(histories, extra); // 630 144
JS
~~~

Those 144 differences measure disagreement between rules. They tell us nothing about the frequency of false alarms in the field. Waiting for another source can also delay a genuine warning. A useful review should show both risks and identify what evidence could distinguish them.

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
