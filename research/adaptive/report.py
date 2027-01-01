"""Summarize first passes. Profile cache allocations outside the timed process."""
import gc
import json
import sqlite3
import statistics
import sys
import tempfile
import tracemalloc
from pathlib import Path
from bench import METHODS, Lookup, trace, fixture

data = json.loads(Path(sys.argv[1]).read_text())
print(data['setup_ms'], data['size'], data['peak_process_KiB'])
for name in ('stable','moving','scan','uniform'):
    for mode in METHODS:
        runs = [r for r in data['runs'] if r['method']==mode and r['stream']==name]
        print(name, mode, *(round(statistics.median(r[k] for r in runs),2)
                            for k in ['ms','p95_us','misses','gains','replay_ms']))
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder)/'deps.db'
    fixture(path)
    for mode in METHODS:
        db = sqlite3.connect(path)
        gc.collect()
        tracemalloc.start()
        cache = Lookup(db, mode)
        for key, _, _ in trace('uniform', 53):
            cache.get(key)
        print(mode, 'current, peak Python bytes', tracemalloc.get_traced_memory())
        tracemalloc.stop()
        db.close()
        del cache
