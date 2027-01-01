"""Follow-up to the recorded raw pilot. Summary data only."""
import itertools
import json
import resource

import numpy as np

from scale import distribution, measure, slow


def compact(weights):
    active = [w for w in weights if w]
    shift = len(weights) - len(active)
    return {k: v << shift for k, v in distribution(active).items()}


def overlap():
    # Withdrawing either of two fast samples alone leaves 1/11 slow.
    # Withdrawing both reveals 1/10. In a fictional dialogue, either
    # independent explanation for a pause prevents it being unexplained.
    def readings(a, b):
        return int(slow(1, 12 - a - b))

    def dialogue(a, b):
        reasons = [name for name, withdrawn in [('delay', a), ('noise', b)]
                   if not withdrawn]
        return int(not reasons)

    for rule in (readings, dialogue):
        base = rule(0, 0)
        weights = [rule(1, 0)-base, rule(0, 1)-base]
        truth = [rule(a, b)-base for a, b in itertools.product([0, 1], repeat=2)]
        estimate = distribution(weights)
        assert truth == [0, 0, 0, 1] and estimate == {0: 4}
        print(json.dumps(dict(case=rule.__name__, replay=truth, additive=estimate)))


def summaries():
    rng = np.random.default_rng(20270102)
    days, services, daily = 1825, 10000, 64000
    buckets, setup = measure(lambda: rng.binomial(daily, .1, (days, services))
                             .astype(np.uint16), 1)
    total, rollup = measure(lambda: buckets.sum(axis=0, dtype=np.int64))
    check, replay = measure(lambda: buckets[1:].sum(axis=0, dtype=np.int64))
    n = daily * days
    old = slow(total, n)

    def correct():
        return slow(total - buckets[0], n-daily)

    new, correction = measure(correct, 31)
    assert np.array_equal(check, total - buckets[0])
    assert np.array_equal(new, slow(check, n-daily))
    print(json.dumps(dict(days=days, represented=n*services, bytes=buckets.nbytes,
                          setup=setup, rollup=rollup, replay=replay, correction=correction,
                          lost=int((old & ~new).sum()), gained=int((new & ~old).sum()))))
    for groups in (12, 32, 64, 1000, 10000):
        ids = np.arange(services) % groups

        def count(method):
            weights = np.zeros(groups, dtype=np.int64)
            np.add.at(weights, ids, new.astype(int)-old.astype(int))
            return method(weights.tolist())

        a, original = measure(lambda: count(distribution), 5)
        b, reduced = measure(lambda: count(compact), 5)
        assert a == b and sum(a.values()) == 2**groups
        print(json.dumps(dict(groups=groups, outcomes=len(a), original=original,
                              compact=reduced, peak_kib=resource.getrusage(0).ru_maxrss)))


if __name__ == '__main__':
    overlap()
    summaries()
