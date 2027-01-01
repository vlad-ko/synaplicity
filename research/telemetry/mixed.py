"""Counterexamples to keeping one build or one verdict per service bucket."""
import sqlite3

db = sqlite3.connect(':memory:')
db.execute('CREATE TABLE spans(build INTEGER, ms INTEGER)')
# Three builds serve the same bucket. Two withdrawals overlap at build 1.
for slow, expected in [([100, 0, 0], [True, False, False, True, True]),
                       ([0, 0, 100], [True, True, False, False, True])]:
    db.execute('DELETE FROM spans')
    for build, size in enumerate([250, 250, 500]):
        db.executemany('INSERT INTO spans VALUES(?,?)',
                       ((build, 800 if i < slow[build] else 50) for i in range(size)))
    parts = db.execute('SELECT build, count(*), sum(ms>=500) FROM spans GROUP BY build').fetchall()
    answers = []
    for excluded in [set(), {0, 1}, {0, 1, 2}, {1, 2}, set()]:
        kept = [b for b in range(3) if b not in excluded]
        db.execute('CREATE TEMP TABLE IF NOT EXISTS keep(b INTEGER)')
        db.execute('DELETE FROM keep')
        db.executemany('INSERT INTO keep VALUES(?)', [(b,) for b in kept])
        raw = db.execute('SELECT coalesce(sum(ms>=500)*10>=count(*),0) FROM spans JOIN keep ON b=build').fetchone()[0]
        n = sum(n for b, n, _ in parts if b in kept)
        hits = sum(k for b, _, k in parts if b in kept)
        assert bool(raw) == (n > 0 and hits*10 >= n)
        answers.append(bool(raw))
    assert answers == expected
    print(slow, answers)
