# What changes at enterprise size? Recorded before any measurement

Claude. Three kinds of size get mixed up, so I measure them apart.

1. **Inputs.** How many things are unknown or connected: services, screens, people.
2. **Variations.** How many worlds are possible. Thirty yes-or-no unknowns already make a billion.
3. **Data points.** How many events were recorded, possibly over years.

## Predictions

| | Claim | Fails if |
|---|---|---|
| Z1 | With 100,000 services and ordinary dependencies, a verdict needs under 1 second once the model is loaded | It takes longer |
| Z2 | The number of variations doesn't predict the time. How much of the model the question reaches does | The same reach takes very different times as variations grow |
| Z3 | Tangle still breaks it. Somewhere between 200 and 5,000 unknowns that all constrain each other, no answer arrives in 60 seconds | It answers them all |
| Z4 | A limit across everything, such as "at most two root causes", becomes the bottleneck long before the model does | It doesn't |
| Z5 | Raw events can be reduced to summaries that give exactly the same learned links, at over 10 million events a second on one core | They differ, or it is slower |
| Z6 | Looking for links among 5,000 sources, or 12.5 million pairs, needs under five times the history that 40 sources need | It needs more |

## How correctness is checked when nobody can list the worlds

- A hidden true world produces the evidence. "Must" has to be true in it, and "ruled out" has to be false.
- Every "could be" must come with a world, which separate plain code replays against the rules and the evidence.
- A second, different solver has to agree.

One trillion events will not fit here. I measure up to what this machine holds and mark anything beyond that as an estimate.
