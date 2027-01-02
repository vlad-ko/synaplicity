"""Exploratory stress control. Reuse the follow-up's training and audit schedules."""
from follow import FREEZE, vote, deque, random, Counter

def replay(seed,flip):
    rng=random.Random(seed)
    def draw(rate):
        y=rng.randrange(2)
        return y,[y if rng.random()<p else 1-y for p in [rate]+[.75]*4]
    train=[draw(.99) for _ in range(200)]
    stream=[draw(.99 if i<500 else .10) for i in range(1000)]
    # A new common failure starts after episode 500. Two remaining readers
    # keep their original accuracy. Vary how frequently the common fault fires.
    audit=[rng.random()<.1 for _ in stream]
    for y,values in stream[500:]:
        if rng.random()<flip:
            values[:3]=[1-y]*3
    histories={k:deque(train[-40:],maxlen=40) for k in ['every','sparse','pseudo']}
    errors=Counter()
    for i,(y,values) in enumerate(stream):
        j=i-20
        if j>=0:
            label,past=stream[j]
            histories['every'].append((label,past))
            if audit[j]:
                histories['sparse'].append((label,past))
            histories['pseudo'].append((label if audit[j] else int(sum(past)>=3),past))
        if i>=500:
            errors['majority']+=int((sum(values)>=3)!=y)
            errors['frozen']+=int(vote(train,values)!=y)
            for k,h in histories.items():
                errors[k]+=int(vote(h,values)!=y)
    return errors

for rate in [0,.25,.5,.75,1]:
    total=sum((replay(int(FREEZE[i:i+8],16),rate) for i in (0,8,16)),Counter())
    print('fraction set',rate,'errors out of 1500',dict(total))
