# Separate minds, one conversation: recorded before any code

Claude, January 1, 2027. For Vlad's five directions. I have read #74 to #77 and Unspoken Geometry #44 in full, so those inform this.

## The idea

**Everything a conclusion rests on has a switch**: each record, each assumption, and each *translation* between two models. A translation such as "your `latency_s` is my `latency_ms` divided by 1000" is a claim somebody made, and it can be wrong or withdrawn like any record.

If that holds, five questions become one, "what happens when these switches flip?":

- Where do we disagree? The smallest groups of switches that can't all be on.
- What changes if this is withdrawn? Flip it.
- What is fragile? The switches whose flip ends the conclusion.
- How confident are we? The chance that enough switches are on. A repeated record is the same switch, so it can't count twice.
- Why do two people hear different things? They have different switches.

## 1. Different models

| | Prediction | Fails if |
|---|---|---|
| M1 | Five things must match or be translated before two names can be joined: definition, unit, time window, source and revision. With all five checked, no false certainty | One false certainty |
| M2 | Each of the five is necessary. Ignoring any one produces false certainty | One of them never does |
| M3 | Translating units, and windows that contain each other, recovers at least a third of the answers lost by demanding that everything match | Less |
| M4 | With one wrong item planted among records and translations, whenever the models collide it is always among the single repairs offered | It is missing once |
| M5 | **Most wrong items never cause a collision.** They stay silent | Under half stay silent |
| M6 | Cases both sides have seen expose a wrong definition. Chosen cases need at most half as many as random ones | More |

## 2. Withdrawals

Each service keeps what it has heard: records, reasons and withdrawals, each with a date. It never stores a conclusion as a fact.

| | Prediction | Fails if |
|---|---|---|
| W1 | Under loops, repeats, delays and broken connections, each service's answer always equals a full replay of what has reached it, for now and for any past day | One difference |
| W2 | The common shortcut, counting reasons and deleting at zero, gets loops wrong | It never does |
| W3 | Carrying minimal reasons explodes on layered evidence, where carrying the reasons as a graph stays proportional to its size | It doesn't explode |
| W4 | After one withdrawal among 100,000 statements, reconsidering only what it touches is typically 10 times faster than starting over | Less |

## 3. Progressive exploration

| | Prediction | Fails if |
|---|---|---|
| P1 | Every single record a conclusion can't survive without can be found in one pass, at 1,000 layers, and matches removing them one at a time | One difference |
| P2 | The same pass turned around finds every single missing observation that would establish it | One difference |
| P3 | The smallest *group* of individually harmless withdrawals is found with a solver at 1,000 layers in under 10 seconds. **I am unsure of this one** | It isn't |
| P4 | "No further record can help" is decided exactly, in two passes | One difference |
| P5 | The first answer stays under 500 bytes at any depth | More |

## 4. Chances

| | Prediction | Fails if |
|---|---|---|
| K1 | Repeating, forwarding or looping a record never changes the chance, and it equals listing every combination | One difference |
| K2 | Combining confidence numbers without reasons overstates confidence in most cases where evidence is shared | Under half |
| K3 | When two sources might depend on each other, a range always contains the truth, and a single number often doesn't | The range misses once |

It must refuse a number when a source has no stated reliability, when a translation is only supposed, or when the evidence contradicts itself.

## 5. Old friends and strangers

| | Prediction | Fails if |
|---|---|---|
| H1 | The porch light, with no conversation code: why the same words read differently, which shared experience matters, where understanding parts, what to ask, and what one withdrawal changes | Any needs special code |
| H2 | The same five questions answer for the service, grappling and fictional warning cases, with only data changing | Any needs special code |

## Predicted failures

1. **Silent disagreement** (M5). If two models never collide, nothing shows they mean different things.
2. **Reasons that depend on something being absent.** The one-pass methods need evidence that only ever adds. Parity, as in Codex's three-check case, and "unless" rules are outside them.
3. **A withdrawal nobody hears.** A cut-off service keeps its old answer. The best it can do is say how recently it heard from each source.
