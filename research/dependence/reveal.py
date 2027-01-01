"""Exploratory follow-up after seeing the hidden-context results."""
from study import block, detect

for domain in range(2):
    original = revealed = 0
    for seed in range(100):
        pair = [block(domain,'hidden',seed,t) for t in range(2)]
        def retained(reveal):
            return set.intersection(*(detect(x,2*c+hidden if reveal else c)
                                      for x,c,hidden in pair))
        before=retained(False)
        after=retained(True)
        assert retained(False)==before
        original+=len(before)
        revealed+=len(after)
    print('domain',domain,'before',original,'after',revealed)
