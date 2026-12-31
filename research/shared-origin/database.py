"""Implementation 2: an ordinary SQLite table and one SQL query. Shares no code with rules.py."""
import sqlite3
SCHEMA='''CREATE TABLE record(history INT, revision INT, id TEXT, kind TEXT, polarity INT, origin TEXT, target TEXT, PRIMARY KEY(history,revision)) WITHOUT ROWID;'''
#        kind        polarity origin target
FACTS={'A':('live',1,'A',None),'B':('live',1,'B',None),'C':('live',1,'A',None),'D':('training',1,'D',None),'N':('live',-1,'N',None),'W':('withdraw',0,None,'A'),'R':('withdraw',0,None,'W')}
# Withdrawal chains here are at most two deep: W is in force unless R is present, A is in force unless W is.
QUERY='''
WITH pin(history,at) AS (SELECT DISTINCT history,revision FROM record),
seen AS (SELECT p.at,r.* FROM pin p JOIN record r ON r.history=p.history AND r.revision<=p.at),
stopped AS (SELECT w.history,w.at,w.target FROM seen w WHERE w.kind='withdraw'
  AND NOT EXISTS(SELECT 1 FROM seen x WHERE x.history=w.history AND x.at=w.at AND x.kind='withdraw' AND x.target=w.id)),
live AS (SELECT s.* FROM seen s WHERE s.kind='live'
  AND NOT EXISTS(SELECT 1 FROM stopped d WHERE d.history=s.history AND d.at=s.at AND d.target IN(s.id,s.origin))),
tally AS (SELECT p.history,p.at,count(CASE WHEN polarity=1 THEN 1 END) messages,count(DISTINCT CASE WHEN polarity=1 THEN origin END) origins,
  coalesce(max(polarity=-1),0) against FROM pin p LEFT JOIN live l ON l.history=p.history AND l.at=p.at GROUP BY 1,2)
SELECT history,at,
  CASE WHEN against THEN 'conflict' WHEN origins>=2 THEN 'corroborated' WHEN origins THEN 'single' ELSE 'empty' END,
  CASE WHEN against THEN 'conflict' WHEN messages>=2 THEN 'corroborated' WHEN messages THEN 'single' ELSE 'empty' END
FROM tally ORDER BY 1,2'''
def write(path,histories):
    db=sqlite3.connect(path); db.executescript(SCHEMA)
    with db: db.executemany('INSERT INTO record VALUES(?,?,?,?,?,?,?)',((h,k,r,*FACTS[r]) for h,p in enumerate(histories) for k,r in enumerate(p,1)))
    db.close()
def read(path):
    db=sqlite3.connect(f'file:{path}?mode=ro',uri=True); out=db.execute(QUERY).fetchall(); db.close(); return out
