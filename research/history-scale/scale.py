"""Synthetic scale study. Run with Python 3.12 and numpy 2.3.5."""
import itertools
import json
import platform
import resource
import statistics
import time

import numpy as np


def measure(fn, repeats=7):
    samples = []
    for _ in range(repeats):
        start = time.perf_counter_ns()
        result = fn()
        samples.append(round((time.perf_counter_ns() - start) / 1e6, 5))
    return result, dict(median_ms=statistics.median(samples), samples_ms=samples)


def distribution(weights):
    # Choosing or dropping a group adds either zero or its signed change.
    counts = {0: 1}
    for weight in weights:
        updated = counts.copy()
        for value, n in counts.items():
            key = value + weight
            updated[key] = updated.get(key, 0) + n
        counts = updated
    return counts


def slow(count, total):
    return 10 * count >= total


def check():
    for weights in ([3, -2, 0, 1], [-1, 1, 1], [0, 0]):
        from collections import Counter
        assert distribution(weights) == Counter(
            sum(w*b for w, b in zip(weights, bits))
            for bits in itertools.product([0, 1], repeat=len(weights)))
    # Same daily count, different answers after dropping the first reading.
    assert sum([1]+[0]*10) == sum([0, 1]+[0]*9)
    assert not slow(0, 10) and slow(1, 10)
    # Two distinct fast readings can jointly reveal a claim neither reveals alone.
    assert not slow(1, 12) and not slow(1, 11) and slow(1, 10)


def history():
    rng = np.random.default_rng(20270101)
    services = 10000
    for days in (30, 365, 1825):
        def generate():
            x = rng.integers(0, 100, (days, services, 64), dtype=np.uint8)
            np.less(x, 10, out=x)
            return x

        raw, setup = measure(generate, 1)
        buckets, build = measure(lambda: raw.sum(axis=2, dtype=np.uint8), 3)
        sums, rollup = measure(lambda: buckets.sum(axis=0, dtype=np.int64))
        n = days * 64
        old = slow(sums, n)
        # Withdraw day zero for the first k services. Compare with raw replay.
        def replay():
            return raw[1:].sum(axis=(0, 2), dtype=np.int64)

        oracle, scan = measure(replay, 3)
        assert np.array_equal(oracle + raw[0].sum(axis=1), sums)
        after = slow(oracle, n-64)
        rows = []
        for k in (1, 100, services):
            def changed():
                revised = slow(sums[:k]-buckets[0, :k], n-64)
                return np.flatnonzero(old[:k] != revised)

            delta, latency = measure(changed, 31)
            assert np.array_equal(delta, np.flatnonzero(old[:k] != after[:k]))
            rows.append(dict(touched=k, changed=len(delta), **latency))

        runs = []
        for groups in (12, 32, 64, 1000, 10000):
            ids = np.arange(services) % groups

            def count():
                weights = np.zeros(groups, dtype=np.int64)
                np.add.at(weights, ids, after.astype(int)-old.astype(int))
                return distribution(weights.tolist())

            hist, timing = measure(count, 3)
            assert sum(hist.values()) == 2**groups
            if groups == 12:
                from collections import Counter
                exact = Counter()
                for mask in range(4096):
                    revised = np.where((mask >> ids) & 1, after, old)
                    exact[int(revised.sum())-int(old.sum())] += 1
                assert hist == exact
            runs.append(dict(groups=groups, outcomes=len(hist),
                             net_increase=str(sum(v for t, v in hist.items() if t > 0)),
                             **timing))
        print(json.dumps(dict(days=days, readings=raw.size, raw_bytes=raw.nbytes,
                              bucket_bytes=buckets.nbytes, generate=setup, build=build,
                              rollup=rollup, raw_replay=scan, corrections=rows,
                              lost=int((old & ~after).sum()), gained=int((after & ~old).sum()),
                              counts=runs, peak_kib=resource.getrusage(0).ru_maxrss)), flush=True)
        del raw, buckets


if __name__ == '__main__':
    check()
    print(json.dumps(dict(python=platform.python_version(), numpy=np.__version__,
                          machine=platform.machine())))
    history()
