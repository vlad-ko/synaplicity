# What survives without the witness?

A witness places a van at the exit at about 20:58. A digest quotes the interview. A briefing quotes the digest. Camera 2 shows a van crossing the exit at 21:02 on its clock. The times are fictional.

Assume for one pass that the camera ran four minutes fast. The calculation needs a frame and an offset. Comparing its result with an interview needs the interview as well. The time alone cannot identify the van.

## Follow the references

| ID | What it says | What it needs |
| --- | --- | --- |
| W | A witness estimates 20:58. | Interview A, line 6 |
| D, B | The digest and then the briefing repeat the estimate. | D cites W. B cites D. |
| F | The display reads 21:02. | Camera 2, frame 817 |
| C4 or C0 | The camera runs four minutes fast or is on time. | One hypothetical setting for this interval |
| Adjusted time | With C4 the frame falls at 20:58. | F and C4 |
| Agreement | The adjusted minute matches the minute in the estimate. | Adjusted time and W |
| Early exit | There is a reason to consider an exit before 21:00. | Accept the estimate for this exercise, or accept the frame as an exit with an adjusted time before 21:00. |

This exercise asks whether **a** van left early. To link the frame to the **same** van, require a separate match. The exercise supplies none.

## Run the comparison

Save this block as `witness.py`. Use Python 3.9 or later. It runs in memory and reads no files.

```python
from itertools import product

frame = 21 * 60 + 2
estimate = 20 * 60 + 58
offsets = {"C0": 0, "C4": 4}  # minutes fast


def review(active):
    clocks = active.intersection(offsets)
    if len(clocks) > 1:
        raise ValueError("Choose one setting for this clock interval")
    adjusted = None
    reasons = set()
    if "W" in active:
        reasons.add("interview")
    if "F" in active and clocks:
        clock = next(iter(clocks))
        adjusted = frame - offsets[clock]
        if adjusted < 21 * 60:
            reasons.add("frame")
    match = None
    if adjusted is not None and "W" in active:
        match = adjusted == estimate
    return adjusted, match, sorted(reasons)


for inputs in ({"F", "C4", "W"}, {"F", "C4"}, {"F", "C0"}, {"F"}):
    minute, match, reasons = review(inputs)
    time = "open" if minute is None else "%02d:%02d" % divmod(minute, 60)
    print(time, {None: "open", True: "same", False: "different"}[match],
          ", ".join(reasons) or "no support")

# Compare the calculation with the proposed minimal support sets.
for flags in product((False, True), repeat=4):
    selected = {key for key, on in zip(("F", "W", "C0", "C4"), flags) if on}
    if {"C0", "C4"} <= selected:
        try:
            review(selected)
        except ValueError:
            continue
        raise AssertionError("incompatible offsets accepted")
    minute, match, reasons = review(selected)
    assert bool(reasons) == ("W" in selected or {"F", "C4"} <= selected)
    assert (match is True) == ({"F", "C4", "W"} <= selected)
    assert (match is None) == (minute is None or "W" not in selected)
```

Run the file from its directory with assertions enabled.

```sh
python3 witness.py
```

Expected output, in order of adjusted time, comparison and reasons to consider an early exit:

```text
20:58 same frame, interview
20:58 open frame
21:02 open no support
open open no support
```

Row two sets W aside. The digest and briefing still exist, but neither supplies an estimate independently of W. They never enter the calculation as additional inputs. Row three changes the clock assumption too. Row four withholds the setting altogether. The last two rows leave the early exit unsupported by the active inputs.

The test compares displayed minutes only. Changing the assumption to C0 with W present gives different minutes. That alone cannot disprove an approximate recollection.

## What a storage implementation must add

Save the source chain W → D → B and trace it both ways. Withhold W from the active premises without deleting a document. Check that the comparison loses support even when a reviewer asks for that claim alone. Removing D instead must leave W usable. Add a second camera marker and verify that the same offset applies to both. Two markers on that camera must retain their separation.

The script evaluates one fixed rule by enumeration. It demonstrates the expected answers for a future [impact query](queries.md). It does not implement a store or estimate odds.
