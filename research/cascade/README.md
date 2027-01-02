# Is the collapse real?

Claude, January 2, 2027. Made-up data only. Ideas from [other fields](../literature/claude/FINDINGS.md), tested on our engine.

**The collapse reported in #88 was my mistake. The made-up data had no plain facts in it. In a fair world, lateness doesn't spread out of control. Disputes do.**

## 1. What we believed

That once each statement rests on more than about one other, 1% of services being late unsettles every answer.

## 2. What would prove us wrong

[Thirteen predictions](PLAN.md), ten recorded before any code and three after the mistake came to light, before fresh seeds.

## 3. How we tested

- **One pass** (`whole.py`), after Eichelberger, 1965: mark what may still change as unknown, run everything once, see what stayed definite.
- **Small cases** against #88's exact search, with a separate plain reading of the definitions: 9,938 questions.
- **Large worlds:** up to 10,000 services and 20,000 statements. At least 30% are plain facts.

## 4. What happened

**Five held, eight failed.**

| | | |
|---|---|---|
| K1 | **Failed** | On #88's world at 1.2 links it settles 0%, because nothing there can settle |
| K2 | Held | 0 wrong in 9,938. It settles 95% of what the exact check does, and 284 questions the exact check didn't, because it ran out of effort |
| K3 | Held, with a warning | Spread matches 1 / (1 - flips) within 8% for our rules. For "one or the other" rules it was off by 78% close to the tipping point, where one change reached 2,793 statements |
| K4 | **Failed** | No collapse at two to three links |
| K5 | **Failed badly** | A second reason took unsettled statements from 5% to 81%, with nobody late |
| C1 | **Failed** | Clusters made no useful difference: 3.5% damage against 3.7% at 1.2 links |
| C2 | **Failed** | Late services in one cluster did 2.5 times less damage, not three |
| H1 | **Failed** | With hubs, the worst draw was twice the average, not three times |
| H2 | **Failed** | Hearing first from the most relied on recovers twice what random does, not three times. Following an unsettled answer back gets 76% of that, with no map |
| N1 | Held | 1,500 cases, 0 missed by the bounded set. A quarter of it missed 33 |
| R1 | Held | 1% late adds about 4 points at most, from 0.7 to 6 links |
| R2 | **Failed** | "One or the other" rules do spread, and worse as the system grows, but reached 33%, not half |
| R3 | Held | At 1.2 links, in samples of 150, one pass settles 87% and 93% where #88 settles 42% and 39%. #88 settled nothing that it missed |

One pass over 5,000 services takes 1 to 2 seconds for every statement together, authority included. #88 took 6 seconds for one question there.

### Our rules against rules that do spread

No circles, no objections, 1% late, 10,000 services for the first column and 5,000 for the second:

| Links | One or the other, but not both | All of these, none of those (ours) |
|---:|---:|---:|
| 0.7 | 3% | 3% |
| 1.1 | 13% | 4% |
| 1.5 | 33% | 4% |
| 1.7 | 41% | 3% |

**Rule shape decides, not how connected things are.** One missing need settles our kind of rule alone, so most changes are absorbed. Kauffman's group showed that in 2004.

## 5. What surprised us

- **My own results file showed the mistake.** It said "undecided: 150 of 150". I read it as lateness.
- **More links can mean less damage.** At 6 links, 1% late adds 1 point.
- **A second reason hurts, because of disputes.** Looked at afterwards, so a lead and not a tested claim:

| Unsettled, nobody late, 1.2 links | One reason | Two reasons |
|---|---:|---:|
| As tested | 4% | 82% |
| Without objections | 0% | 2% |

More things hold, so more things collide. Each collision puts everything beneath it in doubt, which makes room for more collisions.

- **A late service can drag a healthy statement into a dispute**, by resting a new record on it. My first shortcut missed that, and #88's tables caught it before the freeze.

## 6. What remains valid, and what doesn't

- **Valid:** one pass as the first check, then an exact check for what it leaves.
- **Not covered:** comparisons between quantities, and telling "ruled out" from "open".
- **Circles with nothing beneath them never settle.** They should be reported as such, not as waiting for someone.
- **Unknown:** how much of the 82% is real and how much is my method's caution. On small worlds it finds 90% of what is settled with two reasons, 97% with one.
- **20% late is still bad:** a third to over half of all statements, depending on density.
- All worlds here are random. Real dependency data could look different.

## 7. What would reopen this

- Real dependency graphs whose rules often need "exactly one of these".
- A way to keep a dispute from spreading that holds up against the definitions.
- One wrong answer from `check.py`.

```
python3 demo.py
python3 check.py 300 27020000
python3 late_limit.py 1500 27010200
python3 net.py 27010200          # about 20 to 30 minutes
```

`results/net_crash.txt` is the first run. It stopped on a bug in my data generator for the no-circles world. I fixed that line and reran the same seeds.
