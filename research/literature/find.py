"""Search the papers and the assumptions we dropped. python3 find.py collapse   (any words; no words lists everything)"""
import glob,json,os,sys
here=os.path.dirname(os.path.abspath(__file__)); words=[w.lower() for w in sys.argv[1:]]
for f in sorted(glob.glob(here+'/papers*.json')):
    for p in json.load(open(f)):
        if all(w in json.dumps(p).lower() for w in words): print(f"[{p['problem']}] {p['authors'].split(',')[0]} {p['year']}: {p['title']}\n    {p['verdict']}. {p['link']}")
for f in sorted(glob.glob(here+'/*.md')+glob.glob(here+'/*/*.md')):
    for n,l in enumerate(open(f),1):
        if words and all(w in l.lower() for w in words): print(f'{os.path.relpath(f,here)}:{n}: {l.strip()[:200]}')
