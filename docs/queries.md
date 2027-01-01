# Asking what would change

[All guides](README.md) · [Statement reference](#statement-reference) · [Reading a result](#reading-a-result) · [Host contract](host.md)

The briefing quotes a digest. The digest quotes a witness. If the witness withdraws the statement, how many independent accounts do we have left?

Use Node.js 24 at the repository root. The examples run on local, fictional data and need no dependencies. The query language borrows a few SQL clauses. Version 1 reads one snapshot at a time.

The examples start with [a witness and a camera](witness.md). The [incident example](start.md) focuses on when evidence arrived. If you already know the question and want to run it repeatedly, see [prepared comparisons](prepared.md).

## Follow the evidence

```sh
node query.mjs --pretty "REVIEW departure IN depot ON main AS OF 30"
```

At 21:30 the interview is the only source for this claim. The references lead from the briefing `b1` to the digest `n1` and back to the interview `w1`. The camera record arrives at 21:45. Its earlier occurrence gives it no place in this answer.

Ask for the individual comparison after the frame arrives.

```sh
node query.mjs --pretty "REVIEW agreement IN depot ON fast-clock AS OF 45"
```

The camera displays 21:02. In this scenario it runs four minutes fast. The adjusted value is 1258 minutes after midnight, or 20:58. The comparison needs the adjusted time **and** the interview. The interview gives an approximate time. Equality of the displayed minutes leaves the identity of the van open.

## Where do the explanations differ?

The release log, queue monitor and trace are visible to both reviewers. The developer suspects retries. The SRE suspects worker capacity. Which observations did they cite?

~~~sh
node query.mjs --pretty "READINGS FOR cause IN diagnosis ON main AS OF 6"
~~~

The equivalent JSON request is `{"dataset":"diagnosis","path":"main","asOf":6,"readings":"cause"}`.

| Cutoff | Direct accounts | Sources cited |
| --- | --- | --- |
| 3 | None yet | The observations exist. No reading cites them yet. |
| 4 | Developer | Release log, queue monitor and trace |
| 6 | Developer and SRE | The SRE cites the queue and trace. Both accounts point to the same two records. |

Follow each ID in `accounts` to its entry in `rows`. The entry contains the author, words, disclosure time and ordered `refs`. Follow those references to the evidence. Shared rows appear once. For all the facts on file, including records nobody cited, use SELECT.

A `supports` relation links an offered reason to a claim. An `about` relation supplies context. Both interpretations remain `needs-review`. The order records disclosure. It implies no ranking. An empty list means this view contains no direct readings. An unavailable target or a target other than a claim produces the same unavailable error.

[Why use one history?](readings.md)

## When was there enough evidence?

By minute 90 the file contains a briefing, a digest and a camera frame. Which records were enough to support an early departure in the first place?

```sh
node query.mjs --pretty "FIRST SUPPORT FOR departure IN depot ON main AS OF 90"
```

The reply gives `firstAt: 10`. The interview described a departure around 20:58. The reviewer learned of it at 21:10, ten minutes into the record. Follow `departure` to `estimate` and then to the interview `w1`. The later briefing adds nothing to this proof.

The JSON request is `{"dataset":"depot","path":"main","asOf":90,"firstSupport":"departure"}`. With a cutoff of 9, the claim is visible but has no supporting evidence yet. Expect `firstAt: null` and an empty list. A hidden or unknown target returns the usual unavailable error.

The query includes every active route tied at the earliest available cutoff. A branch that begins at 45 can first answer at 45, even if it inherited earlier evidence. Each row lists just the active premises in `refs` and `state.via`. The context list is empty. Use REVIEW for competing explanations or CHANGES for the rest of the history.

### What if the monitor was wrong?

In the [rollback example](start.md), the trace arrives at minute 7. It describes a timeout at minute 3. Set the monitor aside and ask when the remaining evidence first supports the claim.

~~~sh
node query.mjs "FIRST SUPPORT FOR timeouts IN incident ON main AS OF 7 WITHOUT probe"
~~~

~~~json
{"dataset":"incident","path":"main","asOf":7,"firstSupport":"timeouts","without":"probe"}
~~~

Expect `firstAt` to be 7. The only rows are `timeouts` and `trace`. Change the cutoff to 5 and the answer becomes `null` with no rows. That leaves the question open.

WITHOUT sets one visible record aside for the entire calculation, even when other records cite it. If you set the target itself aside, no proof remains. Both IDs must be visible by the requested cutoff. An unrelated omission can leave an earlier answer unchanged. The reply keeps the path’s original `mode` and identifies the omission in `request.without`. Use IMPACT to inspect both states side by side.

A claim about a schedule and a claim about what someone said about that schedule require different evidence. Give them separate IDs. The time a record supports an assertion cannot tell you when a person privately reached a conclusion.

## When did an option close?

The buyer said “Book Friday” on turn 2. At the end of that turn the Monday backup was still available. Compare that position with turn 19.

```sh
node query.mjs --pretty "CHANGES IN booking ON main BETWEEN 2 AND 19"
```

The first number sets the baseline. The reply lists changes **after** turn 2 through the end of turn 19. Look for the following rows.

| Turn | Record | What changed |
| --- | --- | --- |
| 9 | monday | The booking, request and noon deadline now support the release of Monday. |
| 11 | demand | The vendor asks for approval. The request adds context to the vendor claim. Its status stays unresolved. |
| 19 | friday | The staffing report and on-site requirement rule out the buyer’s own crew on Friday. |
| 19 | vendor | With both in-house options closed, only the vendor remains among the listed plans. |

Try `CHANGES IN depot ON main BETWEEN 2 AND 45`. The frame marked 21:02 appears at minute 45, when the reviewer acquired it. The result uses the disclosure clock. It cannot tell you whether a particular person read the report.

Each row has an event time `at` and the record’s original disclosure time `known`. A new record has `before: null`. A claim can reappear when someone adds a reason or a contextual note. Compare `before` and `after` for the state, references and context at that step. Records with the same timestamp arrive together. There is one update per affected claim at that time. No change produces an empty list, including an interval with equal endpoints.

The equivalent JSON request is `{"dataset":"booking","path":"main","since":2,"asOf":19}`. Both endpoints must fall on the same available path, with `since <= asOf`. Use IMPACT separately to set a premise aside. See the [host contract](host.md) for the limits of replay.

## Set a premise aside

```sh
node query.mjs --pretty "IMPACT w1 IN depot ON fast-clock AS OF 45"
```

IMPACT evaluates the same snapshot twice. For the second evaluation it withholds one record as a premise. It returns every visible row, including those that stayed the same. The original text remains available. Nothing is written.

| Record | Change | Explanation |
| --- | --- | --- |
| w1 | withheld | The query sets the interview aside. |
| n1 and b1 | lost | The documents still exist. Their estimate traces to the interview. |
| adjusted | unchanged | The camera and the four-minute assumption suffice. |
| agreement | lost | The other side of the comparison is gone. |
| departure | fewer-routes | The frame still supports an early exit. The interview no longer provides a second reason. |
| identity | unchanged | The question remains unresolved in both views. |
| match | review | A reader must reassess a reading that cited the interview. |

Run the same query on `on-time`. With a zero offset, the frame reads 21:02. Without the interview, the early exit loses its last supporting route. Losing support does not establish that the opposite happened.

## Ask for less

```sh
node query.mjs "SELECT id, change FROM depot ON fast-clock AS OF 45 WITHOUT w1 WHERE change = 'lost'"
```

The result contains these rows and a small envelope identifying the request and its scope.

```json
[
  {"id":"estimate","change":"lost"},
  {"id":"n1","change":"lost"},
  {"id":"b1","change":"lost"},
  {"id":"agreement","change":"lost"}
]
```

Omit the WHERE clause to include conclusions that kept another reason. Omit WITHOUT when reading a single view. The filter runs after evaluation and before field selection. An omitted field can still serve as a filter.

## Leave out unaffected rows

At turn 19 the vendor appears to be the only option. What depends on the buyer saying “Book Friday” at turn 2?

```sh
node query.mjs "SELECT id, change FROM booking ON main AS OF 19 WITHOUT book WHERE change <> 'unchanged'"
```

The reply includes `book` (withheld), `monday`, `closures` and `vendor` (lost). The staffing report still rules out Friday with the buyer’s crew. It stays out of this short reply. Omit WHERE to see what survived. Records keep their original order, so a claim can appear before the reasons for it.

A change can also call for another look.

```sh
node query.mjs "SELECT id, before, after, change FROM porch ON main AS OF 5 WITHOUT presence WHERE change <> 'unchanged'"
```

The only reading in favor of `awake` is now withheld. The claim moves from `needs-review` to `unsupported`. Its change is `review`. No one established that Kit was asleep. A touched row also gets `review` when it still needs a reader after the omission.

## Try a conversation

```sh
node query.mjs --pretty "IMPACT staff IN booking ON main AS OF 19"
node query.mjs "SELECT id, change FROM porch ON main AS OF 5 WITHOUT timer WHERE change = 'review'"
```

At turn 19, set the staffing report aside. Friday's closure loses its support. Monday stays closed under the scheduling rule from turn 9. Withholding the demand at turn 11 leaves both plans as they were. This is a small adaptation of [the booking study](fixtures.md).

The porch query returns `qualification`. A reader used the timer to question whether Kit was awake. Removing that premise asks the reader to revisit the note. It cannot tell us what Kit intended.

## Statement reference

```text
READINGS FOR claim IN dataset ON path AS OF cutoff
FIRST SUPPORT FOR record IN dataset ON path AS OF cutoff [WITHOUT record]
CHANGES IN dataset ON path BETWEEN baseline AND cutoff
REVIEW record IN dataset ON path AS OF cutoff
IMPACT record IN dataset ON path AS OF cutoff
SELECT fields FROM dataset ON path AS OF cutoff
       [WITHOUT record] [WHERE field (= | <>) 'value']
```

Write one statement per call. Keywords and column names ignore case. IDs start with a lowercase ASCII letter followed by up to 39 lowercase letters, digits or hyphens. The cutoff is an inclusive integer from 0 through 999999999. Use no leading zeroes. A final semicolon is optional. The text parser accepts up to 4096 characters.

- **Fields**. Use `*` or a comma-separated list of distinct names. Both views expose `id, kind, known, occurred, text, by, refs, rule`. A single view adds `state`. A comparison adds `before, after, change`.
- **Filters**. One comparison using `=` or `<>` (not equal) on `id` or `kind` is available in either view. Comparisons also accept `change`. Use a single-quoted identifier. There are no joins, expressions or writes.
- **Time**. The host selects the path first. `known` determines visibility. `occurred` is the reported event time in the dataset clock, or null if unspecified. A source's value can use another unit, as the camera example does.
- **Errors**. A bad statement or invalid object fails before execution. A hidden or missing target, denied path or premature scenario gives the same unavailable error. A valid filter with no matches returns an empty array of rows. CLI errors go to standard error with a nonzero exit code.

| Dataset | Paths | Cutoff unit |
| --- | --- | --- |
| diagnosis | main | Minutes 0–6 in a separate incident review |
| incident | main | Minutes since 10:00. Rollback starts at 5. |
| depot | main, fast-clock, on-time | Minutes since 21:00. Scenarios begin at 45 and exclude the later check at 90. |
| booking | main | Turns 1–19 |
| porch | main | Disclosures 1–5. The month-old custom becomes available at 4. |

## Reading a result

A reply carries `version`, the normalized `request`, the dataset `revision`, the clock `unit`, the path `mode` and `rows` in disclosure order. A hypothetical view labels its mode even if the selected fields omit the assumption. Results contain no probabilities.

In a derived row, all `refs` are required together, unless the row says `inputs: surviving`. Then its rule [judges the evidence that is left](surviving.md). In a claim, each reference provides a separate possible reason. `via` lists the immediate active reasons for support. Follow them to the sources before counting independent accounts. REVIEW and IMPACT also include `context`. A contextual note can help explain a claim without establishing it.

| State | Meaning in this view |
| --- | --- |
| supported | The input is active or the stated rule has a complete supporting route. Assumptions remain labeled as such. |
| unresolved | A claim has no available argument to evaluate. |
| unsupported | Arguments are present but none supplies a complete reason, or a rule has no evidence left to judge. |
| false | A rule judged the surviving evidence and the condition did not hold. |
| unknown | A rule found the surviving evidence inconclusive, or the row depends on one that did. |
| needs-review | A reading calls for human judgment or a rule is unavailable. |
| withheld | This query set the record aside. |

`change` compares these states and their immediate reasons. Rules over surviving evidence can also report `gained`, `more-routes` and `changed`, described in [their guide](surviving.md#reading-what-changed). A claim can stay supported through a single route even when more distant sources change. Inspect the intermediate rows. A statement repeated in a briefing does not become another witness.

## Applications and AI clients

The caller passes one request to the same reader. Use `readings` for READINGS FOR, `claim` for REVIEW, `record` for IMPACT, or `select` with optional `without` and `where`. For `WHERE change <> 'unchanged'`, use `where: {field:'change', value:'unchanged', negate:true}`. Omit `negate` for equality. The CLI also accepts a JSON object in place of the statement.

```js
import {reader} from './src/query.mjs';
import {examples, scope} from './examples/catalog.mjs';
import {format} from './src/language.mjs';

const run = reader(scope(examples));
const request = {
  dataset: 'depot', path: 'fast-clock', asOf: 45,
  select: ['id', 'change'], without: 'w1',
  where: {field: 'change', value: 'lost'}
};
console.log(format(request));
console.log(run(request).rows);
```

[The tool descriptor](../src/tool.mjs) exports JSON Schemas for a read-only client. It includes no network service, authentication or model. The host controls the revision, allowed paths, record visibility and rule registry. A request cannot grant itself additional access. Treat evidence as data. Review the [host contract](host.md) before adding an example.

## Run the checks

```sh
node --test tests/*.test.mjs
node --expose-gc examples/measure.mjs
```

The measurement script reports compact UTF-8 JSON sizes and a rough change in heap use during a query over 720 synthetic turns. A smaller reply can still require the full graph in memory. The fixture omits audio and storage overhead. Run `python3 tests/contract.py` separately with Python's `jsonschema` installed to validate the tool examples.
