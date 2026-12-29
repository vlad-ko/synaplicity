# Which part of a memory changes?

Study 03 · The porch light · Companion to Unspoken Geometry

The phrase “I’ll leave the porch light on” may suggest that Kit is awake, that tea is waiting, or simply that Mara can find the door. A timer installed last week weakens one inference. The same timer installed this morning says little about last night. Neither disclosure should erase the tea custom. One word, “Okay”, can support incompatible readings, and a gesture of care can coexist with tension.

## Experiment

Run `node --test research/threads.test.mjs` with Node 24 from the repository root. The module uses ordinary JavaScript data and no dependencies. It models one fictional case. No participant or audio data was collected.

```js
import {snapshot, paths, support, alternatives} from './research/threads.mjs';
const v = snapshot({at:6,branch:'week',voice:'none'});
console.log(paths(v,'together'));
console.log(support(v,'together').map(s=>s.text));
console.log(alternatives(v,'together'));
```

A snapshot selects one disclosure order, timer branch and optional fictional pitch profile. Earlier views omit unavailable records. Each reading belongs to one fictional reader. An update refers to the previous reading and its reason. Reading an update does not alter its target. Source offsets are zero-based UTF-16 ranges with an exclusive end. Time is coarse in this fixture. An event label describes the utterance and reveal order describes when it entered the study. The installation date is inside the timer statement.

| Query | Operation | Failure to watch for |
| --- | --- | --- |
| What did we know then? | Replay to reveal 03 before exposing the older exchange at 04. | A memory appears before its disclosure. |
| What changed? | Compare the state of awake and invite across the two dates. | One revision weakens every reading of the light. |
| Why did the mug matter? | Trace together → return → invite → tea.1 → tea. | A drawing can show a connection no one can explain. |
| What else fits? | Compare unease with ease at 03 using the same words. | One reader disappears into a mean score. |
| How much evidence? | Compare routes with unique span IDs. | Retrieving the same words twice manufactures support. |
| Can we hide a channel? | Switch off interpretations or substitute rising and falling sample values. | Audio metadata leaks into text or rewrites a judgment. |

Overlap ranks other readers’ notes by shared phrase IDs, with ties favoring the nearest disclosure. It is a navigation aid. The alternatives need not disagree. Distinct phrases in the same utterance can be correlated. A span count is not a count of independent witnesses.

## What belongs in the store

Keep recorded events, source spans, acoustic observations, interpretations, revisions and retrieval events distinct. Later work should preserve recording consent, speaker, clock, channel, units, analysis window, measurement error, feature extractor version and audience. Missing audio stays unknown. A synthetic experiment belongs on a separate branch. Never infer pitch from punctuation.

A retrieval trace may make a route easier to find later. It cannot supply new evidence for that route. Model activation as temporary, record the event that revived it, and allow a complete replay without any reinforcement. The demonstration records one explicit reactivation. Learning and decay remain experiments.

Retain a grouped assertion when the interpretation needs a conjunction of observations. Compare it with a plain list of links before choosing a database. The in-memory reference walks every path in a tiny acyclic graph. Path counts can grow exponentially. For larger corpora, cache distinct supporting IDs per revision and request a bounded set of explanations on demand. Keep camera state and decorative geometry outside evidence.

## Research trail

- [Battiston et al., 2020](https://arxiv.org/abs/2006.01764) survey higher-order interactions. A reading can cite several phrases and earlier readings together. The paper does not establish that a particular storage engine is needed.
- [Rossi et al., 2020](https://arxiv.org/abs/2006.10637) represent dynamic graphs as timed events with memory. Compare their learned memory approach with replay from saved events. Future disclosures must stay out of training features for earlier predictions.
- [Atcheson, Sethu and Epps, 2018](https://www.isca-archive.org/interspeech_2018/atcheson18_interspeech.html) report systematic variation in annotator disagreement. Preserve the individual traces and test which readings hold up in a new context.
- [Templeton et al., 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9985966/) found that long gaps had different implications among friends and strangers. Their study concerns pauses, not our fictional pitch intervention. Preserve context separately from a measured interval.

## Decision still open

Does an adaptive association recover a relevant earlier phrase more often than direct links on an unseen conversation? Compare with and without propagation. Record misleading suggestions, omissions and reader disagreement. If spatial structure only helps navigation, keep it in Unspoken Geometry.
