# Two explanations, one history

Decision for [#24](https://github.com/vlad-ko/synaplicity/issues/24), under [evidence replay](https://github.com/vlad-ko/synaplicity/issues/12).

Both engineers can see the same slow checkout. We need a record of who said what about it, even when they agree on every measurement. Splitting the event into two scenarios would suggest that something different happened.

## Store the explanation where it was offered

Append each interpretation as a separate `reading` on the same path. Use a stable ID and put the speaker in `data.by`. Give the claim an ID before appending the accounts. The [diagnosis example](../examples/catalog.mjs) uses `data.about` to attach both explanations to that question.

The existing [history format](history.md) already preserves each record and its references. This change adds a [query](queries.md#where-do-the-explanations-differ) over that format. A new schema or separate database per reader would add no information here.

A later explanation must have its own disclosure time. An earlier revision remains addressable even after another account arrives. Fork when the underlying premise changes, for instance to simulate a different release. An alternative explanation of the original release can stay alongside the first.

## What a client may infer

The host supplies permitted records. The reader starts with direct readings attached by `about` or `supports`, then follows only their premises. Another reading cited on the way appears as evidence. It becomes a direct account only if explicitly attached to this claim. The target claim and its unrelated references stay out of the returned rows.

A missing required source suppresses the dependent reading. Hidden accounts have no placeholder or count. The host must still declare dependencies that would be revealed by the wording itself.

A client can compare IDs and citations. It cannot infer that two explanations contradict one another from their different wording. Both engineers could be right. [Unspoken Geometry](https://github.com/vlad-ko/unspoken-geometry/issues/21) supplies its own authored comparison.

## Reproduce the decision

Run `node --test tests/readings.test.mjs` on Node.js 24. The tests compare the first and latest revisions after closing and reopening SQLite. They also remove the release log from view. Only the explanation that cites it should disappear.
