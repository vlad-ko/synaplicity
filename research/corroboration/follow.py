from check import evaluate,brute
import itertools,math,random
from collections import Counter,deque

FREEZE='cd95e94ac0159879fa5cf3d9157cd33db3a46e28'

def fault_sweep():
    print('number hit / hidden with 0,1,2 extra checks / known with 0,1,2 extra checks')
    for size in range(6):
        results=[]
        for known,extra in itertools.product((False,True),range(3)):
            labels=set()
            for y,hit in itertools.product([0,1],itertools.combinations(range(5),size)):
                reports=[(i,y^(i in hit),[i]+(['shared'] if known and i in hit else []))
                         for i in range(5+extra)]
                r=evaluate(reports)
                assert r==brute(reports,1)
                label=r[2]
                if label in ('yes','no'):
                    label='correct' if (label=='yes')==y else 'wrong'
                labels.add(label)
            assert len(labels)==1
            results.append(labels.pop())
        print(size,*results)

def vote(history,readings):
    hits=[sum(y==values[i] for y,values in history) for i in range(5)]
    return sum(math.log((1+h)/(1+len(history)-h))*(2*v-1) for h,v in zip(hits,readings))>0

def run(seed):
    rng=random.Random(seed)
    def draw(rate):
        y=rng.randrange(2)
        return y,[y if rng.random()<p else 1-y for p in [rate]+[.75]*4]
    train=[draw(.99) for i in range(200)]
    stream=[draw(.99 if i<500 else .10) for i in range(1000)]
    audit=[rng.random()<.1 for i in range(1000)]
    methods=['sparse','every','pseudo']
    histories={k:deque(train[-40:],maxlen=40) for k in methods}
    errors=Counter()
    for i,(y,values) in enumerate(stream):
        j=i-20
        if j>=0:
            label,past=stream[j]
            histories['every'].append((label,past))
            if audit[j]:
                histories['sparse'].append((label,past))
            histories['pseudo'].append((label if audit[j] else int(sum(past)>=3),past))
        predictions={'frozen':vote(train,values),'majority':sum(values)>=3}
        predictions.update({k:vote(h,values) for k,h in histories.items()})
        for k,p in predictions.items():
            errors['stable' if i<500 else 'drift',k]+=int(p!=y)
    print('seed',seed,'audits selected',sum(audit),'released',sum(audit[:-20]),dict(errors))
    return errors

if __name__=='__main__':
    fault_sweep()
    totals=sum((run(int(FREEZE[i:i+8],16)) for i in (0,8,16)),Counter())
    for k,v in sorted(totals.items()):
        print(*k,'wrong',v,'of 1500')
