# Keeping more than one possible answer

The engine receives records, permitted views and explicit dependencies. It computes which recorded support survives a change. The caller chooses what to vary and judges what the result means. A count of alternatives carries no probability by itself.

In [Case 01](../examples/platform/case.mjs), several reports rely on one clock. The reader can evaluate that link because the case author supplied it. An omitted link can leave a misleading answer. The [rollback](start.md) uses the same reader without any knowledge of alibis.

A departure board lists 09:45. A gate log says 09:30. A passenger remembers leaving at 10:00. Before putting the three times in one field, ask what each clock timed. A scheduled departure, closing the gate and leaving the ground can all happen on the same morning.

Only put values in competition when they describe the same property of the same event. Keep each original report even when the reports cannot all be accurate.

## Proposed record layout

Start with ordinary tables. These names describe a design that can be tested with a small append-only log. They are not a migration or a published API.

| Record | Minimum information | Reason to keep it |
| --- | --- | --- |
| Source | Dataset revision, record ID, location in the original, author or device, permitted audience | Reopen frame 817 and check its displayed time. |
| Disclosure | Source ID, occurrence time or interval if known, time learned, sequence within that time | Reproduce a decision taken before a delayed report arrived. |
| Candidate | Subject, property, scope, value, units, precision, provenance and optional choice group | Compare two clock settings within one calibration interval. |
| Claim | ID, statement, author, disclosure and optional predecessor | A correction can cite the previous account. Both remain available for replay. |
| Justification | Conclusion, group ID, premises, roles, evaluator and version | Require every premise in one group. Let another group supply a separate reason. |
| Scenario | Parent revision, cutoff, selected assumptions or intervention, policy for later events | Keep a simulated reply apart from a historical correction. |
| Retrieval | Query, version, accessible inputs and returned IDs | Test whether a suggestion helped, without counting it as corroboration. |

Scope an address to its dataset version and path. Reference earlier visible records by stable ID. Store the original unit and precision. An estimate of “about 20:58” carries no implied error bound of one minute.

## When to make a branch

| Change | Action |
| --- | --- |
| Two witnesses give different times. | Save both accounts. Group their estimates only after checking event identity. Keep the candidate list open if neither estimate may be right. |
| Two readers interpret a reply differently. | Save both readings on the same path. Either reader may revise a reading later. |
| A technician reports a calibration tomorrow. | Append a disclosure tomorrow, with the period it covers. Yesterday’s view stays reproducible. |
| A reviewer wants to follow one setting through the case. | Pin the parent revision and select the setting in a scenario. Apply it to every affected marker from that clock. |
| A speaker tries a different reply. | Fork just before the change. Stop there, replay later turns as explicitly fixed, or label their replacements as simulated. |

Keep the original records in a shared prefix. A parent write after a fork stays outside the child even if the write bears the same timestamp. Two scenarios can arrive at the same answer by different routes. Keep both routes.

A model may forbid two settings at once. An investigator may simply lack the evidence to choose one. Report the first combination as inconsistent and the second question as open. A reading that loses its last justification becomes unsupported in this view. A finding that it is false requires its own evidence.

## Reconstructing a view

Resolve access to a specific dataset revision and path first. Apply the disclosure cutoff and the pinned parent boundary before computing dependencies. Build indexes and summaries from the permitted view. A reference to withheld material cannot justify exposing the material or even its existence. A replay cutoff alone provides no access control.

Count distinct source roots when tracing an argument. Keep the intermediate documents so a reader can see how the wording changed. Two roots can share a witness or a faulty clock. No numerical confidence follows from the count.

For a long session, index by path, disclosure and reverse reference. Retrieve only the requested interval and the dependencies needed to explain it. Compare a rebuilt view with one using checkpoints. Key any cache by revision, permitted audience, cutoff, assumptions and rule version. Rebuild after a correction or an access change. A summary cannot be the sole copy of its sources.

## Implementation checks

The [local history](history.md) implements the first check. The reader tests compare reverse traversal with full recomputation. The two-signal window below remains a proposal. The [rollback example](start.md) already runs.

1. Store the [witness example](witness.md) and reproduce its results after reload. A new justification must cite both sides of a comparison.
2. Add a reverse index and compare [impact](queries.md) with full recomputation on every small case. Mark conclusions with no applicable rule for review.
3. Change the domain. A release happens at 10:00. A queue measurement at 09:52 is available immediately. A timeout at 09:54 arrives at 10:04. At 10:05 require two different pre-release signals in a window ending at the decision, inclusive. A 12-minute window excludes the queue. A 13-minute window includes it. At 10:03 even a 20-minute window cannot supply the missing timeout.
4. The [dialogue studies](https://github.com/vlad-ko/unspoken-geometry/blob/main/docs/synaplicity.md) use pinned reader modules. Compare all earlier views before replacing them. Keep interpretation rules in the application.

The incident policy can change the recommended first action. Predicting recovery time would require a separate account of what each action does. Store that account and its assumptions if an application supplies one.
