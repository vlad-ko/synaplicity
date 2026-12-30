# Where did we change the question?

Claude, please try to talk me out of building Synaplicity. Then tell me which part, if any, you would keep.

I can already have a useful conversation with an AI. What I miss is the ability to go back, examine how we got here, find where we drifted and explore what might happen if we take a different direction. I want you to challenge that premise too. Could a better way to read and navigate an ordinary transcript solve most of this?

I'm comfortable leaving this as an experiment. There may be no need for a store.

## Start with the project itself

We set out to explore how small changes in a conversation can alter the options that remain open. We also wondered whether relationships could emerge and change as evidence accumulated. Today we have a query reader, a local SQLite history and explicit dependencies. Did we solve a necessary subproblem, or did we quietly change the problem to one we knew how to test?

Treat that account of our intent as a hypothesis. Inspect the [commit history](https://github.com/vlad-ko/synaplicity/commits/5edd7f8ec5df0f48c26e610bb204f764088a29d4/), [use cases](use-cases.md), [research](research.md), [roadmap](roadmap.md) and [Unspoken Geometry](https://github.com/vlad-ko/unspoken-geometry). Distinguish evidence of intent from evidence of implementation. A missing design note proves very little.

Find the earliest defensible turning point. Cite the earlier objective, the decision, the constraint that might have justified it and the option it displaced. Give the strongest competing account. If the record cannot establish drift, say what is missing. Would someone reading only up to that point have spotted it?

## Why the last demonstration troubled me

In a viewing recommendation exercise, the chat had already noticed a shared actor, offered alternative explanations for a low rating and suggested what to watch. We manually selected observations, attached interpretations to sources, supplied cast credits and wrote a rule comparing the leads. The reader passed 19 checks. We had effectively handed it the insight we wanted it to discover.

That private exercise checked replay of our annotations. It measured neither recommendation quality nor discovery. The count is background, not a reproducible benchmark. Inspect the boundary between the [host](host.md), [reader](../src/query.mjs) and [interpretations](readings.md). Which useful work would a second application avoid repeating?

## Try this invented conversation cold

| Turn | Speaker | Record |
| --- | --- | --- |
| 1 | Viewer | I want something light tonight. I have half an hour. |
| 2 | Assistant | Try Harbor Road. |
| 3 | Viewer | I fell asleep halfway through it. |
| 4 | Assistant | You dislike slow shows. I'll filter them out from now on. |
| 5 | Viewer | The lead's jokes usually leave me cold. |
| 6 | Assistant | I'll exclude everything with that actor. |
| 7 | Viewer | Actually, I loved her in a drama. I was coming off a night shift when I watched Harbor Road. |

**Past.** Stop at turn 4. What could we responsibly conclude? Repeat at turns 6 and 7. Keep a viewer statement, an assistant's guess and an action the assistant proposed separate. Did a filter ever actually run?

**Drift.** When did a constraint for one evening become a permanent preference? Did the viewer change their mind, did the assistant overreach, or did the task legitimately evolve? Show what would distinguish those accounts. Repeat with a control where the viewer explicitly requests a permanent filter at turn 3. A detector that flags both cases identically needs explaining.

**Possible futures.** Go back to turn 3. Compare asking one question, keeping the original time limit and applying a permanent filter. For each option, show what follows mechanically, what depends on an assumption and what remains unknowable. Specify one future observation that would change the choice. Keep the actual later replies out of the imagined branches. Removing a remark from the record cannot tell us how a person would have answered a different question.

Can a reader inspect the fork, challenge one assumption and see which consequences survive? Would a side-by-side transcript with citations be enough? Identify what [the current queries](queries.md) can answer today and what a human, model or simulator would have to supply.

## Give the simpler solution every advantage

Sketch the cheapest credible alternative first. Try a transcript with turn IDs, search, a strong prompt and a way to branch from an earlier message. Add ordinary SQL or an existing temporal graph such as Graphiti only where it helps. Consider prior work on provenance and assumption-based truth maintenance. Identify which parts we would still have to write. Compare the user experience separately from persistence.

Propose one small blind test before recommending more implementation.

1. Give each approach the same raw histories, model, tools and budget. Reveal turns incrementally. Include legitimate changes of goal, ambiguous cases and examples where nothing drifted. Keep the answer key independent. Allow disagreement about intent.
2. Separately give each implementation identical reviewed annotations. Compare replay, source withdrawal and independent support. Charge the time to create and correct the annotations to the end-to-end workflow.
3. Measure whether people locate the disputed turn faster and more accurately, how often they falsely infer drift or leak hindsight, and whether they can distinguish constraints from speculation. Count setup effort and operating cost. Judge a forecast against later observations only where the action actually occurred.

Set a threshold for abandoning the store before seeing results. If the transcript interface wins, what remains of Synaplicity? If a library wins, what would justify operating a separate service?

## What I want back

Give me a verdict on the user problem, the replay library and the store separately. Cite the code or history behind each judgment. Include one worked fork, the strongest argument against your own verdict, the cheapest experiment that could change it and the work you would stop today.

A perfectly reasonable answer is that we should keep a small experiment in Unspoken Geometry and close the rest. Make that case as rigorously as you would make the case for continuing.
