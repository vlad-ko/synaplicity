"""Exploratory repair after the two-switch failure. Different query from follow.py."""
import itertools
import json

from scale import measure


def no_emergence(n):
    # Count settings with no adjacent withdrawals, grouped by last switch.
    keep, drop = 1, 0
    for _ in range(n):
        keep, drop = keep + drop, keep
    return keep + drop


if __name__ == '__main__':
    for n in range(2, 17):
        expected = sum(all(10 < 12-a-b for a, b in zip(bits, bits[1:]))
                       for bits in itertools.product((0, 1), repeat=n))
        assert no_emergence(n) == expected
    for n in (32, 1000, 10000):
        count, times = measure(lambda: (1 << n)-no_emergence(n), 11)
        print(json.dumps(dict(switches=n, any_new_claim=str(count), **times)))
