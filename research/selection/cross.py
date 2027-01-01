"""Separate SQL replay including revision and visibility filtering."""
import json
import sqlite3
from pathlib import Path

db = sqlite3.connect('file:events.db?mode=ro', uri=True)
db.execute('CREATE TEMP TABLE edges(a,b)')
db.execute('CREATE INDEX links ON edges(a)')
answers = []
for tenant, t, who, target in json.loads(Path('queries.json').read_text()):
    db.execute('DELETE FROM edges')
    db.execute('''INSERT INTO edges SELECT a,b FROM events e
      WHERE tenant=? AND known<=? AND audience IN (0,?)
      AND COALESCE((SELECT active FROM revisions r WHERE r.id=e.id
        AND r.known<=? ORDER BY known DESC LIMIT 1),1)=1''',(tenant,t,who,t))

    def reach(extra):
        return {r[0] for r in db.execute('''WITH RECURSIVE seen(x) AS (
          SELECT b FROM edges WHERE a=0 UNION SELECT ?
          UNION SELECT b FROM edges JOIN seen ON a=x WHERE x<>0
        ) SELECT x FROM seen''',(extra,))}

    seen = reach(-1)
    answers.append('conflict' if 0 in seen else 'must' if target in seen else
                   'ruled out' if 0 in reach(target) else 'open')
with open('answers.json','x') as out:
    json.dump(answers,out)
