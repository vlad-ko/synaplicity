# When setting evidence aside reveals something

[All guides](README.md) · [Host contract](host.md) · [Query reference](queries.md)

Five people have keys to the vault. Four have alibis. Only Eve is unaccounted for.

Three of those alibis depend on one station clock. Set the clock aside and **three more people become unaccounted for**. The conclusion that only one person is left falls at the same moment.

```sh
node examples/surviving.mjs
```

```text
Set aside: clock
  sole     supported -> unsupported   lost
  out-ada  false -> supported         gained
  out-ben  false -> supported         gained
  out-cy   false -> supported         gained
  out-dee  false -> false             unchanged
  out-eve  supported -> supported     unchanged
```

An ordinary rule cannot do this. It needs every input, so setting evidence aside can only take support away. A rule over **surviving evidence** is asked again with whatever is left.

## Ask for it in two places

The record says how its inputs are judged. The host registers a rule of the same kind.

```js
{id:'out-ada', kind:'derived', known:1, refs:['keys','gate'],
 data:{text:'Ada is unaccounted for.', by:'Case file', rule:'unaccounted-1', inputs:'surviving'}}

const rules = new Map([['unaccounted-1', {inputs:'surviving', apply([key, ...alibis]) {
  if (key.status !== 'supported') return {status:'unsupported'};
  return {status: alibis.some(a => a.status === 'supported') ? 'false' : 'supported'};
}}]]);
```

If the two disagree, or the rule is missing, the answer is `needs-review`. Neither kind of rule can be mistaken for the other.

The rule receives **every** input in reference order as `{id, status, value}`, including the ones that no longer hold. It returns a status and, if useful, a scalar value. Keep it pure and version its name, as for any rule.

## Three ways of not being supported

| Status | Meaning | With a 10% threshold |
|---|---|---|
| `false` | Judged on the surviving evidence, and it does not hold | 8 slow requests in 100 |
| `unsupported` | Nothing is left to judge | Every reading was withdrawn |
| `unknown` | The evidence leaves it open | The rule cannot tell yet |

`needs-review` keeps its meaning: a person has to read something, or a rule is unavailable.

**Open inputs stay open.** If any input is `unknown` or `needs-review`, the engine does not call the rule. It passes that status on. A rule that can decide anyway, such as "at least one report is confirmed", registers with `open:'judge'` and sees the open inputs.

**A claim is never `false`.** It collects separate reasons, and one that fails says nothing about the others. To show why a claim has no support, read its reasons. Ordinary rules keep the same caution: a `false` input leaves them `unsupported`.

## Reading what changed

| Change | Meaning |
|---|---|
| `gained` | It holds now and did not before |
| `lost` | It held before and does not now |
| `more-routes`, `fewer-routes` | It still holds, with more or fewer active inputs |
| `changed` | The inputs were exchanged, the value moved, or it went from one kind of "not supported" to another |
| `review` | One side needs a person, and it was not gained |

On these rules, `via` lists the inputs that hold, even when the answer is `false`. `inactive` lists the ones that do not. Together they give the reason for a "no" as well as for a "yes". An input stays linked while inactive, so restoring it is noticed.

## What belongs where

| The engine | Your application |
|---|---|
| Keeps every link, active or not, and finds everything a change can reach | Decides which evidence to link, **including evidence that changes nothing today** |
| Calls a rule with the inputs as they stand at a pinned revision | Writes the rule: thresholds, exclusions, "only one left", "newest first" |
| Keeps `false`, `unsupported` and `unknown` apart and carries them forward | Decides when too little evidence means `unsupported` and not `false` |
| Resolves overlapping withdrawals and restorations | Turns "set aside release 3" into the sources it covers |
| Names the change and the inputs behind it | Decides what the change means, whom to tell and what to do |
| Hides a judgment when one of its inputs is hidden from the reader | Sets access, and says so if an answer is missing for that reason |

The engine contains no threshold, ratio or time window. The same mechanism answers different questions:

- **Investigation:** who is left once an alibi falls?
- **Incident response:** which slow service was a faulty release hiding?
- **Product recall:** if the latest inspection is withdrawn, what did the one before it say?
- **Research:** does the effect appear once a flawed study is excluded?

## What stays the same

Records without `inputs` keep their meaning. [One test](../tests/existing-rules.test.mjs) replays 56,661 answers recorded from the engine before this change, and compares them byte for byte.

A saved record carries the option, so a pinned revision always asks for the same kind of judgment. Reproducing an old answer still needs the same rule version from the host. An engine older than this option **refuses** a history that uses it.

## Limits

- **Inputs are fixed when the record is written.** Evidence that arrives later needs a new edition of the judgment, and the old edition has to be withdrawn. [The tests](../tests/surviving.test.mjs) show the pattern. It is more work than it should be.
- **Two conclusions cannot each depend on the other's absence.** References point backwards, so the circle cannot be written. It would have no single answer.
- **The engine trusts the rule.** It cannot tell a wrong threshold from a right one.
- **Evidence nobody linked is never considered.** If an application drops the readings below a threshold, no later correction can bring them back.
- [Minimum search](minimum.md) rejects these rules, because it assumes that removing evidence only removes support.
- Each affected rule looks at all its inputs again. A rule with very many inputs costs that much at every correction.
