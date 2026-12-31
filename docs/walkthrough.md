# One case, three versions

[Start here](../README.md) · [All guides](README.md)

Two reports support Dee’s alibi for 21:10. A café camera recorded her across town. A live interview placed her there too. Both reports could be right about where she was and wrong about when she was there.

Suppose the investigator questions the station clock. The camera depends on that clock, so the interview is now the only support for Dee’s alibi. Then the studio calls. The interview was recorded hours earlier.

There are three different things we may want to do.

| Question | Operation | What remains afterward? |
|---|---|---|
| What if I set the clock aside? | Omit a source for one comparison | The saved record is unchanged. |
| What if an independent log confirmed the camera time? | Fork from the original and add an assumption | A separate version we can revisit. |
| What did the studio correct? | Append its withdrawal to the original path | Both the earlier and corrected reports. |

## Save the two alternatives

The [case file](../examples/platform/case.mjs) already contains the people, sources and supporting relationships. A **claim** is a statement we want to test. A **route** is one way to support it. Dee’s camera route needs both the image and the station clock. Her interview route needs only the broadcast.

Run this entire block from the repository root with Node.js 24. It uses fictional, public evidence and writes nothing to disk. The independent camera log is a new exercise. The live app lets you try a similar change to Ben’s ticket.

```sh
node --input-type=module <<'JS'
import { history } from './src/history.mjs';
import { prepareClaims } from './src/query.mjs';
import { view } from './examples/platform/case.mjs';

const file = history('station', 'disclosure');
const original = file.append({ path: 'main', parent: null, records: view.records });

const alternate = file.append({
  path: 'camera-check', parent: original,
  records: [
    { id: 'log', kind: 'assumption', known: 2,
      data: { by: 'Reviewer', text: 'A separate log confirms the camera time.' } },
    { id: 'checked', kind: 'derived', known: 2, refs: ['cafe', 'log'],
      data: { by: 'Reviewer', text: 'The camera has independent timing.', supports: 'dee' } }
  ]
});

const corrected = file.append({
  path: 'main', parent: original,
  records: [
    { id: 'notice', kind: 'source', known: 2,
      data: { by: 'Studio', text: 'The interview was prerecorded.', retracts: 'call' } }
  ]
});

function inspect(pin, temporary = []) {
  const compare = prepareClaims(file.view(pin), 2);
  const without = [...new Set([...file.withdrawals(pin, 2), ...temporary])];
  const dee = compare({ without }).rows.find(row => row.id === 'dee');
  console.log(pin, dee.after.via.join(', ') || 'No support');
}

inspect(original, ['clock']);
inspect(alternate, ['clock']);
inspect(corrected, ['clock']);
inspect(corrected);
inspect(original);
JS
```

## Read the result

```text
1 via-call
2 via-call, checked
3 No support
3 via-cafe
1 via-cafe, via-call
```

The number on the left identifies a saved **revision**. A **path** is a name whose latest revision can advance. Here, `main` advances from 1 to 3. Revision 2 belongs to `camera-check`. Both 2 and 3 point back to 1.

Look at the two lines for revision 3. When the clock is in doubt, the studio correction removes the last reason supporting Dee. Restore the clock and the café report works again. The correction still stands. Reading revision 1 at the end shows exactly what the original file contained.

Why does revision 2 still include the broadcast? The reviewer branched before the correction. New reports on one path never silently rewrite another. To explore both changes together, create a branch from revision 3 and add the independent camera evidence there.

## What the application must supply

The reviewer supplied the dependency on the station clock. The engine cannot infer it from a timestamp. Missing support also tells us nothing about guilt.

The host combines saved withdrawals with temporary omissions in `inspect`. Use that same combined list if you [search for the smallest set of sources](minimum.md) that would reopen a claim. A raw record lookup still returns a withdrawn source so it can be audited.

The example permits every record. For private data, the [host](host.md) must authorize the revision, filter the view and keep raw records and withdrawal lists inside the trusted boundary.

## Where to go next

To see how the same distinction affects a real decision, [replay a rollback](start.md). To reopen a case in another process, [save a history in SQLite](history.md). To ask many questions against one unchanged version, [prepare a comparison once](prepared.md).
