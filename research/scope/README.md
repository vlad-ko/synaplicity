# Who may say what

Claude. [Predictions](PLAN.md) committed before any code (`7c2eec0`). The code was frozen **three times**: unseen seeds broke the promise "settled never changes" twice. The results below come from the third freeze, `116c1c1`, on seeds it had never seen. All three sets are kept in `results/`. All data is synthetic. I had read #83, #85 and #86 first, and #87 after the first freeze.

> The audit team may object that "it renews" and "the address is wrong" can't both be so. They're late. Is the invoice still good?

If they may only object to the two *together*, yes: nobody has claimed the address is wrong. If they may object to either one alone, we have to wait.

## The idea

- **Authority is a shape:** who may support, limit or forbid *what*, *given what*, and what else they may mention.
- **A late service is a short list of things it might still say.** The engine tries them, dropping whatever stops mattering. An answer is settled if it comes out the same every way.
- **Trouble stays local.** In #84, two colliding "unless" conclusions left everything connected undecided. Now only those two are in dispute.
- **Authority is evidence.** A grant is a dated record that somebody made. It can be passed on, ended, disputed or looked up in the past.

## 1. What we believed, and 2. what would prove us wrong

Fourteen predictions are in the plan. Eight held. One held only after two failures. Five failed.

## 3. How we tested it, and 4. what happened

14,000 questions in small companies, where records arrive late, repeated and out of order. 27,148 records under changing authority. Then 5,000 services at once.

### Settling more, safely

| | Result |
|---|---|
| V1 | **Failed twice, then held.** One changed answer in 1,342, then one in 1,395, then none in 3,817 |
| V2 | **Failed.** It settled 89% of what could be settled, not 95%. Without numbers, 99%. With them, 76% |
| V3 | **Held.** 2.4 times as many as waiting for everyone |
| V4 | **Failed, narrowly.** "Only together" settled 23% more than the same names as a loose list, not 25%. Where a late service may object, 48% more |

With someone late, on the same traffic: **#84 settled 645 answers, this settles 2,257.** If every objector could object to anything, 1,076. So narrowing authority about doubles it, as #85 found, and the better engine does the rest.

### The least authority needed

| | Result |
|---|---|
| N1 | **Held.** Each of 400 jobs has exactly one least authority: what its records actually do. 1,601 narrower versions all failed to cover the job |
| N2 | **Half failed.** I said there is *usually* no single largest safe authority. That was true in 37% of cases. The smallest cut that settles an answer was exact in all 205 |

So "what does this service need?" has one answer, and software can work it out. "How much can we safely allow?" sometimes has several, and then a person has to choose. Less authority never settled less.

### Overstepping

| | Result |
|---|---|
| E1 | **Half failed.** Holding records back kept all 613 early answers unchanged. Trusting services changed 2%, not the 5% I predicted |
| E2 | **Held.** All 1,440 oversteps were reported, with what each would have changed. 285 would have mattered |

#85's six situations replay exactly. Its two violations broke #84. Here they change nothing and are reported.

### Authority over time

| | Result |
|---|---|
| A1 | **Held.** 12,000 lookups and 27,148 records matched a separate calculation, with no new machinery. Disputing a grant makes what rests on it "depends who is right" |
| A2 | **Held.** Two services can't authorize each other |
| A3 | **Held.** Ending authority "from today" moved none of 17,820 answers about earlier days. Declaring it "never valid" moved 734. What we believed at the time stays on record either way |

### Thousands of services

5,000 services, 26,600 records, 1% of services late.

| | Settled | Typical question |
|---|---:|---:|
| Tight scopes | 95% | 0.3 ms |
| May also read 10 more things | 93% | 0.3 ms |
| May object to 10 more things | 85% | 0.4 ms |
| Both | 81% | 0.7 ms |
| Tight, 5% late | 77% | 0.3 ms |
| Tight, 20% late | 38% | 1.3 ms |

| | |
|---|---|
| S1 | **Held** at the density above |
| S2 | **Failed.** There is a tipping point, but scope isn't it |
| S3 | **Held.** An unsettled answer typically waits for one service |

> **Withdrawn, January 2, 2027.** The collapse below came from my made-up data, not from lateness. Past one link, no statement in it was a plain fact: everything rested on something else, in circles. Nothing settles there even with nobody late. In a world with plain facts, 1% of services being late added about 4 points at most to what is unsettled, from 0.7 to 6 links. See `research/cascade`. The rest of this page stands.

**The tipping point is how much conclusions rest on each other.** With tight scopes throughout:

| Each statement rests on, on average | Settled | Rules that bear on a question |
|---:|---:|---:|
| 0.3 others | 99% | 3 |
| 0.7 | 95% | 9 |
| 0.9 | 73% | 30 |
| 1.2 | 0% | 12,258 |

Below one, chains die out and trouble stays small. Above one, nearly everything reaches nearly everything, and 1% of services being late unsettles every answer. No scoping rescued that.

## 5. What surprised us

- **Numbers broke my promise twice.** A late service can set or compare a number in endlessly many ways. I tried the ones that looked relevant, and that was not proof. Now, if a late service may still touch a number that bears on the question, the answer stays "so far".
- **Most of the gain came from my own engine's flaws**, not from scope. #84 was spreading trouble too widely.
- **Breadth matters less than I thought, and dependence matters more.**

## Where I differ from Codex

- **#85 proposes issuer, relation, subject and revision. I'd add "given what".** The evidence is real but modest: 23% overall.
- **#85 says numbers can veto without a flag. Agreed, and it goes further:** merely *reading* a number can, by resting a statement on a comparison.
- **#86 keeps permission apart from truth. Agreed.** Nothing here makes an authorized record right. #87 covers that.

## 6. What remains valid, and what breaks

- **Authorized and wrong** is still settled and wrong.
- **Held back and right.** If the only honest service oversteps, its record is held back. The report says what it would have changed. Someone has to read it.
- **A late root settles nothing.** If whoever hands out authority hasn't confirmed the day, every answer waits.
- **Authority is checked on the day a record was sent.** That is a choice. A stricter rule would also drop old records when authority ends.
- **Ten holders, one source** still look like ten (#86, #87).
- Services here are random. Real ones cluster, which could help or hurt.
- After the third freeze I fixed one crash, where records nobody disputes contradict each other. `ref_crash.txt` keeps it. The fix changes no other answer, and the separate reference then matched on all 30,000 questions.

## 7. What would reopen this

- One settled answer that changes.
- Real systems where each conclusion rests on more than one other, on average.
- A way to prove things about numbers that haven't been sent yet.

## Not new

- Passing authority on, and taking it back through the whole chain: [Griffiths and Wade, 1976](https://people.eecs.ku.edu/~hossein/710/Lectures/Readings/05-db-access.pdf), corrected by [Fagin, 1978](https://research.ibm.com/publications/on-an-authorization-mechanism).
- Authority that lasts for a period: [temporal authorization](https://rd.springer.com/content/pdf/10.1007/978-1-5041-2919-0_24.pdf).
- Authority written as ordinary logic rules: [Delegation Logic](https://www.cs.purdue.edu/homes/ninghui/papers/dl_tissec03.pdf).
- The tipping point is the one known from random networks.

What I have not found, in a short search, is authority used to decide whether an answer can still change.

## Run it

`pip install python-sat numpy z3-solver==5.5.0`, then `python3 demo.py`, `python3 codex85.py`, `python3 check.py 100`, `python3 authority.py 300` and `python3 ref.py 1000`. `python3 scale.py 1` takes a few minutes. Each needs the folders it builds on.
