"""Python 3.11+ standard library. Use a new directory for each seed."""
import argparse
import json
import random
import sqlite3
import time
from collections import Counter, defaultdict, deque
from pathlib import Path


def generate(seed):
    rng = random.Random(seed)
    db = sqlite3.connect('events.db')
    db.execute('CREATE TABLE events(id INTEGER PRIMARY KEY, tenant INT, day INT, known INT, audience INT, a INT, b INT)')
    db.execute('CREATE TABLE revisions(id INT, known INT, active INT)')
    queries = []
    for tenant in range(10):
        names = list(range(1, 50001))
        rng.shuffle(names)
        ids = list(range(tenant*100000+1, (tenant+1)*100000+1))
        rng.shuffle(ids)
        target, other = rng.sample(range(1000), 2)
        batch = []
        for block in range(1000):
            x = names[block*50:block*50+50]
            def emit(a, b, day, known, audience=0):
                rid = ids.pop()
                batch.append((rid, tenant, day, known, audience, a, b))
                return rid

            # Disjoint background components. Interleaved dates and random IDs.
            for _ in range(90):
                a, b = rng.sample(x[16:], 2)
                day = rng.randint(1, 1825)
                emit(a, b, day, min(1825, day+rng.randrange(90)), rng.randrange(3))
            depth = rng.randint(3, 7)
            first = emit(0, x[0], rng.randint(1, 25), 30)
            for j in range(depth):
                emit(x[j], x[j+1], 40+j, 50+j)
            for _ in range(7-depth):
                emit(x[8], x[9], 43, 50)
            if block == target:
                y = x[depth]
                db.executemany('INSERT INTO revisions VALUES(?,?,?)',
                               [(first, rng.choice([1200,1400]), 0), (first, rng.choice([1500,1650]), 1)])
                emit(0, y, 100, rng.choice([1300,1550]), 1)
                emit(y, 0, 90, rng.choice([1250,1600]), 2)
                cases = [(1100,2),(1200,2),(1300,1),(1300,2),(1500,2),
                         (1600,2),(1700,1),(1800,1),(1825,2)]
                rng.shuffle(cases)
                for t, who in cases + [cases[0]]:
                    queries.append([tenant,t,who,y])
            elif block == other:
                rid = emit(x[depth], 0, 250, rng.choice([1700,1800]))
                db.execute('INSERT INTO revisions VALUES(?,?,?)', (rid, 1810, 0))
                emit(0, x[9], 135, 270)
            else:
                emit(x[12], 0, 42, 150)
                emit(0, x[13], 130, 135)
        db.executemany('INSERT INTO events VALUES(?,?,?,?,?,?,?)', batch)
    db.commit()
    assert db.execute('SELECT count(*) FROM events').fetchone()[0] == 1000000
    db.close()
    Path('queries.json').write_text(json.dumps(queries))


def closure(pairs, extra, queue):
    seen = set(extra)
    if queue:
        edges = defaultdict(list)
        for a, b in pairs:
            edges[a].append(b)
        todo = deque(seen)
        while todo:
            for b in edges[todo.popleft()]:
                if b not in seen:
                    seen.add(b)
                    todo.append(b)
    else:
        while True:
            previous = len(seen)
            for a,b in pairs:
                if a in seen:
                    seen.add(b)
            if len(seen) == previous:
                break
    return seen


def verdict(rows, q, queue=True, recent=False):
    _, t, who, y = q
    pairs = [(a,b) for day,k,v,a,b,changes in rows
             if k <= t and v in (0,who) and (not recent or day > t-365)
             and all(t < start or t >= end for start,end in changes)]
    # Split 0 into true antecedent and false consequent.
    pairs = [(a,b or -1) for a,b in pairs]
    base = closure(pairs, [0], queue)
    if -1 in base:
        return 'conflict'
    if y in base:
        return 'must'
    return 'ruled out' if -1 in closure(pairs,[0,y],queue) else 'open'


def check():
    db = sqlite3.connect('file:events.db?mode=ro', uri=True)
    qs = json.loads(Path('queries.json').read_text())
    answers, recent = [], []
    for tenant in range(10):
        edits = defaultdict(list)
        for rid,k,on in db.execute('SELECT * FROM revisions ORDER BY known'):
            if on:
                edits[rid][-1][1] = k
            else:
                edits[rid].append([k, float('inf')])
        rows = [(d,k,v,a,b,edits.get(r,())) for r,d,k,v,a,b in db.execute(
            'SELECT id,day,known,audience,a,b FROM events WHERE tenant=?',(tenant,))]
        for q in qs[tenant*10:tenant*10+10]:
            result = verdict(rows,q)
            assert result == verdict(rows,q,False)
            answers.append(result)
            recent.append(verdict(rows,q,recent=True))
    print(Counter(answers), 'one-year errors', sum(x!=y for x,y in zip(answers,recent)))
    if Path('answers.json').exists():
        got = json.loads(Path('answers.json').read_text())
        assert len(got) == len(answers)
        print('mismatches', [i for i,x in enumerate(got) if x!=answers[i]])
        assert got == answers


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['generate','check'])
    parser.add_argument('seed', nargs='?', type=int, default=42)
    args = parser.parse_args()
    start = time.monotonic()
    if args.action == 'generate':
        generate(args.seed)
    else:
        check()
    print(args.action, time.monotonic()-start)
