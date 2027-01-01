"""Synthetic what-if reads. Run with Python 3.10+ on Linux."""
import json
import platform
import random
import resource
import sqlite3
import statistics
import tempfile
import time
from collections import OrderedDict, Counter
from pathlib import Path

N, WIDTH, LIMIT = 4096, 32, 128
METHODS = ['sql', 'static', 'lru', 'protected']
clock = time.perf_counter_ns


def fixture(path):
    db = sqlite3.connect(path)
    db.execute('''CREATE TABLE deps(release, item, slow, n, suspect_slow, suspect_n,
                PRIMARY KEY(release,item)) WITHOUT ROWID''')
    rng = random.Random(53)
    source = []
    for release in range(N):
        batch = []
        for item in range(WIDTH):
            # Independent source and a release under investigation.
            a, b = rng.randrange(16), rng.randrange(8)
            batch.append(((a, 100), (b, 30)))
        source.append(batch)
        db.executemany('INSERT INTO deps VALUES (?,?,?,?,?,?)',
                       ((release, i, a+b, 130, b, 30)
                        for i, ((a, _), (b, _)) in enumerate(batch)))
    db.commit()
    db.close()
    return source


def trace(name, seed):
    rng = random.Random(seed)
    for i in range(6000):
        start = (i//750)*256 if name == 'moving' else 0
        if name == 'uniform':
            key = rng.randrange(N)
        elif name == 'scan' and i%300 >= 150:
            key = 64 + ((i//300)*150 + i%300 - 150) % (N-64)
        elif name == 'scan' or rng.random() < .85:
            key = start + rng.randrange(64)
        else:
            key = rng.randrange(N)
        yield key, rng.randrange(3), rng.randrange(2)


def oracle(batch, rev, version):
    # Revision 0 is the parent. Siblings add a late fast or slow batch.
    extra = [[], [(0, 20)], [(10, 20)]][rev]
    def verdict(parts):
        slow, count = map(sum, zip(*parts))
        return slow / count >= [.10, .12][version]
    return tuple((i, verdict([a,b]+extra), verdict([a]+extra))
                 for i, (a,b) in enumerate(batch))


class Lookup:
    def __init__(self, db, mode):
        self.db, self.mode = db, mode
        self.protected = OrderedDict()
        self.recent = OrderedDict()
        self.freq = Counter()
        self.calls = self.misses = 0

    def get(self, key):
        self.calls += 1
        if self.mode == 'static' and self.calls <= 600:
            self.freq[key] += 1
            if self.calls == 600:
                self.keep = set(dict(self.freq.most_common(LIMIT)))
                self.freq.clear()
        if key in self.protected:
            self.protected.move_to_end(key)
            return self.protected[key]
        if key in self.recent:
            rows = self.recent[key]
            if self.mode == 'protected':
                self.protected[key] = self.recent.pop(key)
                if len(self.protected) > 96:
                    k, v = self.protected.popitem(last=False)
                    self.recent[k] = v
            elif self.mode == 'lru':
                self.recent.move_to_end(key)
            return rows
        self.misses += 1
        rows = tuple(self.db.execute('SELECT item,slow,n,suspect_slow,suspect_n '
                                    'FROM deps WHERE release=? ORDER BY item', (key,)))
        if self.mode == 'sql' or (self.mode == 'static' and
                                  (self.calls < 600 or key not in self.keep)):
            return rows
        if len(self.recent)+len(self.protected) == LIMIT:
            self.recent.popitem(last=False)
        self.recent[key] = rows
        return rows


def ask(cache, key, rev, version):
    ds, dn = [(0,0), (0,20), (10,20)][rev]
    pct = 10 + 2*version
    return tuple((i, (s+ds)*100 >= (n+dn)*pct,
                  (s+ds-x)*100 >= (n+dn-y)*pct)
                 for i,s,n,x,y in cache.get(key))


def run(path, mode, requests, expected):
    db = sqlite3.connect(path)
    cache = Lookup(db, mode)
    times = []
    for q, want in zip(requests, expected, strict=True):
        start = clock()
        answer = ask(cache, *q)
        times.append(clock()-start)
        if answer != want:
            raise ValueError((mode,q,answer,want))
    db.close()
    return dict(method=mode, ms=sum(times)/1e6, p50_us=statistics.median(times)/1000,
                p95_us=sorted(times)[5699]/1000, misses=cache.misses,
                resident=len(cache.recent)+len(cache.protected))


def main(path):
    start = clock()
    source = fixture(path)
    result = dict(setup_ms=(clock()-start)/1e6, size=path.stat().st_size,
                  sqlite=sqlite3.sqlite_version, python=platform.python_version(), runs=[])
    for j, name in enumerate(['stable','moving','scan','uniform']):
        for seed in [53, 54, 55]:
            requests = list(trace(name, seed))
            expected = [oracle(source[k],r,v) for k,r,v in requests]
            gains = sum(not a and b for rows in expected for _,a,b in rows)
            offset = (seed+j)%4
            order = METHODS[offset:]+METHODS[:offset]
            for mode in order:
                stats = run(path,mode,requests,expected)
                replay = run(path,mode,requests,expected)
                if stats['misses'] != replay['misses']:
                    raise ValueError('unexpected replay behavior')
                result['runs'].append(dict(stream=name,seed=seed,gains=gains,
                                           replay_ms=replay['ms'], **stats))
    result['peak_process_KiB'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        main(Path(folder)/'deps.db')
