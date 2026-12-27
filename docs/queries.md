# Asking what would change

**Design proposal.** The examples describe the interface we want to test. This repository does not ship a query server. The [witness calculation](witness.md) runs locally.

A reviewer selects the sentence “The times agree.” The first question is which times. The second is what remains if one of them is wrong.

## Look back with REVIEW

```text
REVIEW departure IN depot ON fast-clock AS OF 45
```

```json
{"claim":"departure","dataset":"depot","path":"fast-clock","asOf":45}
```

The operation name selects the handler. The two forms must resolve to the same validated request. In this example the cutoff counts minutes since 21:00 on the case date. The interview enters at minute 10. The digest and briefing arrive at 17 and 24. The frame arrives at 45. The hypothetical path starts at 45.

At 30 on the original path, show the interview and its derivatives. At 45 on the scenario path, identify the four-minute offset as an assumption. Return the dataset revision, clock unit, original claim, attributed assessments, source locations and the references used by each assessment. A trace can follow only the links an author or evaluator supplied. Require a test for missing premises.

## Look forward with IMPACT

```text
IMPACT w1 IN depot ON fast-clock AS OF 45
```

```json
{"record":"w1","dataset":"depot","path":"fast-clock","asOf":45}
```

Here IMPACT means “set aside this record as a premise for this review.” It has no write effect. Run the original view and the changed view against the same pinned inputs. Return the changed reasons even if the final answer remains the same.

| Item | Expected result | Reason |
| --- | --- | --- |
| Interview digest and briefing | Lose their basis for the estimate | Both trace to w1. Their texts remain available. |
| Adjusted frame time | Still 20:58 under C4 | The frame and offset suffice. |
| Same displayed minute as the estimate | Unsupported | The comparison has lost its second input. |
| Support for an early exit | Survives with one fewer reason | The adjusted frame still supplies a route. |
| Same vehicle | Unresolved throughout | No matching evidence was supplied. |

Walk reverse references to find candidates. Re-evaluate each applicable group with its recorded rule version. Report the before and after reasons and whether evaluation finished. If a reading has no executable rule, flag it for its author. Traversing a reference alone never establishes that a conclusion changed.

## Human and model clients

A form, a text query and a tool call should reach the same handler. The host fixes access and resolves the revision. Reject unknown fields and out-of-scope paths. Treat quoted evidence as data. A model can propose a reading with citations. Keep the proposal distinct from the sources, including after repeated retrieval.

Use the same fixtures through both interfaces. Compare normalized requests and full structured results. Check unavailable paths, hidden references, ties at the cutoff and a correction received after the fork. Test that an inaccessible record cannot affect a visible count, a suggestion or an explanation. Keep the experiment read-only until the access checks exist.

A future adapter can map this contract to [MCP tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools). Investigation-specific terms can stay in a [CASE](https://caseontology.org/ontology/intro.html) adapter. Neither integration is required for replay.
