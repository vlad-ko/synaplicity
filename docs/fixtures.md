# Testing the store with dialogue

These are hand-written examples from the [porch light](https://github.com/vlad-ko/synaplicity/pull/2) and [booking](https://github.com/vlad-ko/synaplicity/pull/3) drafts. The second includes the first. Both use local JavaScript. The examples run without a renderer. Neither connects to a general store yet.

## Run the fixtures

Use Node.js 24 and Git. From a clone with the project as `origin`, create a separate worktree. Choose an unused directory. The following commands leave the original checkout in place.

```sh
git fetch origin research/room-to-move
git worktree add --detach ../syn-study 594871f8dbcc669b0fff132eeee502aa36fa4bd6
cd ../syn-study
node --test research/threads.test.mjs research/position.test.mjs
```

Expect 12 passing tests. If a module is missing, check the working directory and revision. Run the remaining commands from that worktree.

## A light on a timer

Mara asks if Kit will still be up. Kit promises to leave the porch light on. Mara says “Okay.” Only later does a reader learn that the light once meant tea was waiting.

At disclosure 3, keep the earlier custom out of the result. At 4, it becomes available. At 5, give one reader a timer installed last week and another a timer installed this morning. Only the first installation could have controlled last night’s light. A reader can reconsider whether Kit was awake and still think tea was offered.

```sh
node --input-type=module <<'JS'
import {snapshot, support} from './research/threads.mjs'
const view = snapshot({at:6, branch:'week', voice:'none'})
console.log(support(view, 'together').map(s => s.text).join(' / '))
JS
```

```text
porch light / Okay / porch light / tea for you / your blue mug / just in case
```

There are two occurrences of “porch light.” Keep both source addresses. The example uses zero-based UTF-16 offsets with an exclusive end. Count a phrase reached twice by the same address once. The number of distinct addresses says nothing about independent witnesses.

For the adapter test, compare six disclosures, both timer settings, three voice settings and both states of the reading switch. Check all 72 combinations against the original snapshots, projected values and phrase IDs. The voice samples are synthetic. A missing recording has no pitch.

## A booking that matters later

```sh
node --input-type=module <<'JS'
import {replay} from './research/position.mjs'
for (const reply of ['book', 'hold']) {
  for (const accept of [true, false]) {
    const s = replay(19, reply, accept)
    console.log(reply, accept, s.remaining, s.sole)
  }
}
JS
```

```text
book true 1 true
book false 2 false
hold true 2 false
hold false 3 false
```

The last columns give the number of plans still in play and whether only one remains. The count includes unresolved plans. Booking, forwarding and the noon rule close Monday at turn 9. A separate requirement and an accepted staffing report close the in-house Friday plan at turn 19. Both closures are needed for the vendor to be the only listed choice.

In the [witness exercise](witness.md), either route can support an early exit. Here both routes are required. Swapping those rules should fail a test. Compare all 19 turns under both replies and both attitudes to the report. Until turn 19, accepting or contesting it must make no difference.

## What the studies leave open

[Higher-order interactions](https://arxiv.org/abs/2006.01764) suggest testing whether a grouped assertion preserves a dependency lost in pairwise links. [Temporal graph networks](https://arxiv.org/abs/2006.10637) offer a later comparator for learned recall. Hold the disclosure cutoff fixed when comparing retrieval methods. Keep the simpler list if it recovers the same sources.

The application owns what the light means, who can staff a job and how to draw a line. A storage adapter passes references and selection rules across the boundary. The test of that boundary is whether the camera example still runs with every dialogue module removed.
