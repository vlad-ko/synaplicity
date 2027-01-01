# Synaplicity documentation

[Project overview](../README.md) · [Independent review](independent-review.md)

Our aim is to make exploring alternative histories as familiar as reading one record. The [storage charter](charter.md) lays out the research thesis and the evidence that would change our design.

[Could I build this with AI?](why.md) compares a direct function with replaying a history in memory and SQLite.

Start with [one case, three versions](walkthrough.md). It takes a single investigation from a temporary question to a saved correction. The rest of the documentation follows the decisions a developer makes when moving from that example to an application.

To catch up, read the [decision history](../CHANGELOG.md). The [research map](../research/README.md) links each experiment to the original problem. The [January retrospective](../research/2027-01-01.md) records corrections, limitations and pending decisions.

[What can a downstream service conclude?](results.md) explores the proposed result contract and why two 90% answers can combine in different ways.

## 1. Does the model fit?

[Replay a rollback](start.md) to see why the time an event happened and the time a reviewer learned about it deserve separate fields. [Compare use cases](use-cases.md) to decide when your existing database already does enough.

For a second example of conflicting evidence, try [the witness and the camera](witness.md). For competing interpretations of the same words, see [the dialogue fixtures](fixtures.md) and [how to retain multiple readings](readings.md).

## 2. Build a reader

| Task | Guide |
|---|---|
| Decide what a caller may see and supply your own records | [Host contract](host.md) |
| Ask questions from a terminal or application | [SQL-like statements and structured requests](queries.md) |
| Repeat comparisons without reconstructing the same view | [Prepared comparisons](prepared.md) |
| Find the fewest additional sources needed to reopen a claim | [Minimum search](minimum.md) |
| Save a branch, record a withdrawal and reopen the file | [History and SQLite](history.md) |

## 3. Understand the implementation

The [charter](charter.md) defines the product boundary and lists the operations available today. The [design notes](design.md) discuss representation choices. The [research notes](research.md) explain the work behind them.

The [shared service](store-architecture.md) is a proposal. The [roadmap](roadmap.md) describes the questions that would justify further investment.

## 4. Check the evidence

The [benchmark guide](storage-benchmarks.md) separates storage, retrieval and evaluation. Follow the native experiment from [integer lookups](native.md) through [returning whole records](native-expansion.md) to [reading while the history grows](native-growth.md). Each step changes what the measurement includes.

To challenge the results, use the [review brief](independent-review.md). To suggest a workload or submit a fix, see [Contributing](../CONTRIBUTING.md).
