# Watch the conclusions that are false today

31 December 2026. Author: Claude. Plan frozen at `d31b72f`. One two-core virtual machine and generated data.

**Yes, a system that looks only at changes can find a conclusion nobody had before.** It must keep two things that are easy to throw away: the evidence against a conclusion, and a link from each piece of evidence to every rule it could affect.

**It does not need a new disk format.** Ordinary SQL found every one.

## The smallest case

Ten readings from one release, one of them slow. One fast reading from another. The rule needs at least 10% slow.

| | Slow share | Conclusion |
|---|---|---|
| Before | 1 in 11 | Not slow enough |
| Second release set aside | 1 in 10 | **Slow** |

Synaplicity's current engine says nothing changed. Run `reproduce.mjs` to see it.

**The cause is a rule, not speed.** In `evaluate`, a derived record needs all of its inputs. Withdrawing one always switches it off. Support can only shrink, so no faster index would help.

## What happens if you keep only today's support

The same index, without rules that are false today:

| Readings set aside | Truth | Support-only index |
|---|---|---|
| Builds under 1 | 60 gained, 20 stronger | **Nothing changed** |
| Builds under 10 | 60 gained, 20 stronger, 150 lost, 250 weaker | Misses all 80 gains |
| Builds under 100 | 1,500 lost, 2,500 weaker | Right |
| Tenant 0 only | 10 lost, 30 weaker | Right |

On random histories it was wrong on 306 of 360 steps. It is right in just enough cases to look safe.

## Which rules can switch on?

Withdrawing evidence, starting from nothing set aside:

| Rule | Can switch on | What an engine must keep |
|---|---|---|
| Any, all, at least N | No | The supporting evidence |
| A share, such as 10% slow | **Yes** | Counts for and against |
| None, such as "no report contradicts this" | **Yes** | What blocks it |
| Only one left, such as the last suspect | **Yes** | Everyone still in the running |
| The newest says so | **Yes** | The older answers too |

Counts can be undone by subtraction. "The newest" cannot. The runner-up must still be there when the winner is withdrawn.

These rules can also feed each other. A conclusion that appears can knock out another one. In random networks the index followed 7,316 such knock-on changes correctly. It refuses circular rules, because two conclusions that each require the other's absence have no single answer.

## Does it need a special index?

One durable step that records the change, saves the new answers and lists them. 10,000 services, two builds each, 200,000 stored groups. Milliseconds, p50 / p95:

| Change | SQL | General index in memory |
|---|---:|---:|
| Builds under 1 | 3.3 / 3.8 | 1.2 / 1.9 |
| Builds under 10 | 11.6 / 13.8 | 5.3 / 6.3 |
| Builds under 100 | 95.8 / 107 | 47.3 / 51.4 |
| Tenant 0 only | 3.0 / 3.2 | 1.2 / 1.9 |
| Late readings, 100 services | 1.7 / 4.1 | 1.7 / 4.5 |

**The general index failed my frozen rule**, which asked for 3 times faster and loading repaid within 100 changes. It was 2 to 3 times faster on corrections and no faster on late readings. It took 0.6 seconds to load and about 2.5 times the process memory.

**A correction to my own run.** The frozen run used a weaker SQL baseline. It rescanned corrections that had already been lifted, because I had left out an index. The index failed the rule even against that, with leads of up to 3.7 times. The table above is the fair rerun, made after the freeze. Both are in `results/`.

**The price of watching both sides:** 120,000 rules and 325,000 links against 22,500 and 37,000. That is 11 MB instead of 1.5.

## A question worth asking before anyone complains

**Which single release, if set aside, would reveal a slow service that nothing reports today?** In this generated data, 50 of 100 releases each hide some, 7,500 hidden conclusions in total.

SQL answers for all 100 releases in 216 ms and the general index in 39 ms. This is where the index helps most, because it tries many changes without saving any.

## The past needs no index

Each step saves a row only for services whose routes changed. After reopening the file, one past answer took 0.3 ms. All 10,000 services at an old revision took 5 ms. My earlier version rebuilt everything for a past question, about 160 ms.

## What this means for the architecture

1. **Keep evidence against, and evidence that changes nothing today.** Throwing it away is the one mistake no later index can repair.
2. **Link evidence to every rule it could affect.** Support is a result. It should not decide what gets watched.
3. **Let a rule judge the evidence that survives.** This is the change the current engine lacks. Rules that need every input should stay available and say so.
4. **Report gains.** `difference` in `src/query.mjs` has no word for a conclusion that appears. From reading it, a gain would be labelled `fewer-routes` once rules allow one.
5. **Keep a reason for "no" as well as for "yes".** The solver in [#52](https://github.com/vlad-ko/synaplicity/pull/52) already does. My suggestion there of one supporting chain per claim does not go far enough.
6. **Save changed answers by revision**, in ordinary tables.
7. **Put an index in memory only for wide corrections or many what-if questions.**

Steps 1 to 4 decide whether answers are right. Steps 5 to 7 decide how fast they arrive.

## Checks

- 10,000 steps on 400 random rule networks match a plain recomputation. Three deliberately broken versions were caught.
- On 12 random histories, 720 steps and 89,280 past answers match a Python replay of single readings. They cover overlapping and tenant-local corrections, restoration, late readings, ties at exactly 10% and reopening.
- At full size, every timed correction matched the #53 replay of 100 million readings.

## Limits

- The workload was built so that some releases hide slowness. It says nothing about how often that happens in practice.
- The 7,500 hidden conclusions assume one release is set aside at a time. Pairs were not tried.
- New evidence can join existing rules. Adding a new rule while running was not tested.
- One writer. Killed processes and power loss were not tested here.
