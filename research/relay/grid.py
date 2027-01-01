"""All weights use integer units. Outcome index is 4*A + 2*B + C."""
import json


def allocations(total=10, bins=8):
    if bins == 1:
        yield (total,)
    else:
        for n in range(total+1):
            for suffix in allocations(total-n, bins-1):
                yield (n,)+suffix


def bounds(key, n=10):
    a,b,c = key[:3]
    if len(key)==3:
        return max(0,a+b+c-2*n), min(a,b,c)
    ab,ac,bc = key[3:]
    # Each of the eight cell weights must be nonnegative.
    return (max(0,ab+ac-a,ab+bc-b,ac+bc-c),
            min(ab,ac,bc,n-a-b-c+ab+ac+bc))


def trial():
    coarse, pairs = {}, {}
    product_errors = loose = count = 0
    for w in allocations():
        count += 1
        a,b,c,ab,ac,bc = [sum(v for i,v in enumerate(w) if i&m==m)
                          for m in (4,2,1,6,5,3)]
        key = (a,b,c,ab,ac,bc)
        for d,k in ((coarse,key[:3]),(pairs,key)):
            lo,hi = d.get(k,(10,0))
            d[k] = (min(lo,w[7]),max(hi,w[7]))
        product_errors += a*b*c != 100*w[7]
        # Marginal-only propagation through (A & B) | (A & C)
        low = max(0,a+b-10,a+c-10)
        high = min(10,min(a,b)+min(a,c))
        truth = w[5]+w[6]+w[7]
        assert low <= truth <= high
        loose += high > a  # a known ceiling when A is recognized on both paths
    assert count == 19448
    for d in (coarse,pairs):
        assert all(bounds(k)==extremes for k,extremes in d.items())
    return dict(allocations=count,marginal_groups=len(coarse),pair_groups=len(pairs),
                pair_groups_still_open=sum(l<h for l,h in pairs.values()),
                pair_groups_narrower=sum(v!=coarse[k[:3]] for k,v in pairs.items()),
                wrong_product=product_errors, upper_above_shared_input=loose)


if __name__=='__main__':
    print(json.dumps(trial()))
