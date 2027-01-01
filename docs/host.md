# Supplying a view

[All guides](README.md) · [Query reference](queries.md) · [Local history](history.md)

## One API for people and agents

The API is still in development. Our goal is an AI-native layer where an agent can give a reviewer the precise question it asked, together with the revision and evidence needed to check the answer.

Today the [CLI](queries.md) accepts text or JSON. Both pass through the same validator and reader. The [tool descriptor](../src/tool.mjs) publishes schemas. The host selects the permitted view. A request cannot grant access or append evidence. There is no hosted agent or natural-language endpoint.

A portable record of an agent’s finding, with its source snapshot and a separate review step for proposed links, is [planned work](roadmap.md).

## Connect a reader

The query reader takes a synchronous function. Given a dataset ID, path and cutoff, it returns one pinned view or null. The [example catalog](../examples/catalog.mjs) supplies frozen arrays. A storage adapter can instead read the records from a versioned log. No code in the query reader imports the example catalog.

## A minimal host

```js
import {reader} from './src/query.mjs';

const records = [
  {id:'released', kind:'claim', known:0,
   data:{text:'The package left the warehouse.', by:'Dispatcher'}},
  {id:'scan', kind:'source', known:2, occurred:1,
   data:{text:'Outbound scan', by:'Door 7', supports:'released'}}
];

const run = reader((dataset, path) => {
  if (dataset !== 'warehouse' || path !== 'main') return null;
  return {revision:'warehouse-v1', mode:'record', unit:'minute', start:0,
    records, rules:new Map(), allow:id => true};
});
console.log(run('IMPACT scan IN warehouse ON main AS OF 2').rows[0].change);
```

Expect `lost`. At minute 1 the scan has occurred, but the system has yet to learn of it. The same IMPACT request at minute 1 returns an unavailable error.

## Rules for an adapter

Return append-ordered rows with unique IDs. Pin a fork to the parent revision at creation, including the sequence within a timestamp. A later parent write with an identical time must stay outside the branch. Restrict the dataset in the host before returning the view. The example allowlist is an in-process filter. It offers no protection from a caller with access to the underlying data.

Each row has an ID, integer disclosure `known`, optional integer `occurred`, a kind and a data object with `text` and `by`. Optional `refs` point to earlier non-claim records on this path. A claim must appear before its arguments. Claims are terminal questions in this version. Chain derived records to build longer explanations.

| Input | Role |
| --- | --- |
| source, assumption | Supply an active input with an optional scalar `data.value`. Keep scenarios separate. |
| derived | Require all references. With no rule, the conjunction suffices. A versioned `data.rule` receives the active input values in reference order. Return a scalar for support or null for no support. Set `data.inputs` to `surviving` to judge [whatever evidence is left](surviving.md) instead. |
| reading | Attribute a human interpretation to its author. Cite the records it uses. A changed premise flags the reading for review. |
| claim | Collect alternatives as they arrive. A record's `data.supports` names the earlier question it can support. `data.about` attaches context only. |

### Apply corrections consistently

An omitted ID can represent a temporary experiment or a saved withdrawal. Keep those inputs separate in the application so that undoing a temporary choice cannot reinstate a withdrawn report. For public data the [walkthrough](walkthrough.md) shows how to combine them. For restricted data, first establish the authorized view and the policy for notices that readers cannot see. Passing the raw withdrawal list to an untrusted caller can reveal hidden IDs.

### Version the rules

Use pure rules selected by the host. Give each version a distinct name. Prohibit hidden reads inside a rule. An unknown rule requires review. The engine does not parse statements for evidence.

Declare `data.requires` for records whose wording reveals a source that is not a premise. If the source is hidden or unavailable, suppress the dependent record. In the camera case the question about vehicle identity mentions the interview. It must disappear with an access restriction on that interview, although withholding the interview in a permitted scenario leaves the question visible. These are deliberately different operations. Missing references are conservatively suppressed, so validate completeness at ingestion.

## Cost of a question

Build the permitted graph once per request. Evaluate inputs in append order and claims last. For IMPACT, follow reverse references from the withheld input. Reuse unaffected results in the second pass. Keep a full evaluation available through `reader(resolve, {fullScan:true})` and compare the two paths in tests.

For a fixed number of selected fields, work and temporary space scale with visible records and references, plus the scan of the supplied snapshot, rule costs and output size. REVIEW still builds the index. Projections trim the reply. Neither projection nor a small WHERE result guarantees a small working set.

Before changing memory layout, measure larger real workloads with permitted data. Try an index keyed by revision, access scope and cutoff if rebuilding dominates. If serialized results dominate, measure transport compression separately. Recheck the original answers after every optimization. The [local history adapter](history.md) persists revision batches in SQLite. A filtered query still materializes the selected path. Trusted hosts can retrieve one unfiltered record with [get](history.md#read-one-stored-record).

## Comparing disclosure times

CHANGES resolves the host once at the upper cutoff. Return the complete permitted prefix in nondecreasing disclosure order. One revision, rule registry and visibility policy cover the entire interval. A baseline before the path start is unavailable. A late correction belongs at its disclosure time, even if it describes an earlier event.

The result answers what this pinned record showed at each cutoff under the supplied access policy. A host that changes permissions or rules over time must supply an appropriate historical view before making claims about individual access. For distinct writes at the same timestamp, pin a revision to inspect an intermediate write.

A derived record uses fixed, earlier inputs. Only terminal claims can gain new links. The reader evaluates each ordinary record once, collects simultaneous links, then evaluates each affected claim once per disclosure time. It skips empty ticks. A frequently updated claim can produce a large reply because each event includes its cumulative reasons and context.

## Earliest support

FIRST SUPPORT uses one permitted view at the upper cutoff. It requires records in nondecreasing disclosure order. The current model has immutable inputs, pure fixed rules and terminal claims. A supported non-claim therefore has all its premises at disclosure. For a claim the earliest supported immediate reason sets the time, subject to the path start. A traversal from the target returns the active premises at that cutoff.

With WITHOUT, check both IDs against the permitted view at the final cutoff. Evaluate the target’s dependencies once with the named record withheld. A later omission does not move the start of the path. The query models a fixed exclusion, even if the record was actually disputed much later.

This shortcut would fail if a host silently replaced a source, revoked a premise or changed rule semantics in place. Keep versions separate. The query cannot reconstruct a historical permission change or the time a reader saw a message.
