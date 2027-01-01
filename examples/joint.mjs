// Research example. Node.js 24, no external packages.
import assert from 'node:assert/strict';

// All four outcomes are logically allowed. Weights represent probability mass
// in hundredths under one fixed model, revision and observer.
let checked = 0, wrong = 0;
const possible = new Set();
const ranges = new Map();
for (let both = 0; both <= 100; both++) {
  for (let onlyA = 0; onlyA <= 100-both; onlyA++) {
    for (let onlyB = 0; onlyB <= 100-both-onlyA; onlyB++) {
      const a = both + onlyA, b = both + onlyB;
      const key = a*101 + b;
      const [lo, hi] = ranges.get(key) ?? [101, -1];
      ranges.set(key, [Math.min(lo,both), Math.max(hi,both)]);
      if (a === 90 && b === 90) possible.add(both);
      if (a*b !== 100*both) wrong++;
      checked++;
    }
  }
}
assert.equal(checked, 176851);
assert.equal(ranges.size, 10201);
for (const [key, bounds] of ranges) {
  const a = Math.floor(key/101), b = key%101;
  assert.deepEqual(bounds, [Math.max(0,a+b-100), Math.min(a,b)]);
}
assert.deepEqual([...possible], Array.from({length:11}, (_,i)=>80+i));
console.log({checked, marginalPairs:ranges.size, wrong, bothWhen90:[...possible]});
