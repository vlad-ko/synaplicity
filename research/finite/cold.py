"""Cold cost of irrelevant variables for the same question."""
import json, tracemalloc, gc, statistics, sys
from pathlib import Path
from finite import compile_case, index, scan, bits, timing

d=json.loads((Path(sys.argv[1])/'domains/service.json').read_text())
q=next(q for q in d['questions'] if q['id']=='s4')
for k in [0,4,8,10]:
    model=d|{'unknowns':d['unknowns']|{f'unused{i}':'bool' for i in range(k)}}
    def build(): return compile_case(model,q)[0]
    rows=build()
    assert bits(index(rows,1),1)==scan(rows,1)==(True,False)
    def cold_scan(): return scan(build(),1)
    def cold_index(): return bits(index(build(),1),1)
    def peak(fn):
        gc.collect()
        tracemalloc.start()
        fn()
        p=tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        return p
    def measure(fn):
        samples=[]
        for _ in range(5):
            gc.collect()
            samples.append(timing(fn))
        return samples
    print(json.dumps(dict(extra=k,worlds=len(rows),build_ns=measure(build),
        index_only_ns=measure(lambda:index(rows,1)),cold_scan_ns=measure(cold_scan),
        cold_bits_ns=measure(cold_index),peak_bytes=peak(cold_index))),flush=True)
