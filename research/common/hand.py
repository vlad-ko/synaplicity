"""The warning domain written by hand in SQL, by someone who knows the questions in advance. python3 hand.py"""
import json,re,sqlite3
SCHEMA="""
CREATE VIEW worlds AS WITH b(x) AS (VALUES(0),(1)) SELECT t.x threat,d.x drill,f.x fault,c.x copy3 FROM b t,b d,b f,b c;
CREATE TABLE plans(plan TEXT PRIMARY KEY, wait INT, silent INT);
INSERT INTO plans VALUES('as it was',1,0),('silent',0,1),('wait 0',0,0),('wait 1',1,0),('wait 2',2,0),('wait 3',3,0),('wait 4',4,0),('wait 5',5,0);
CREATE VIEW screens AS SELECT *, (threat OR drill) s12, CASE WHEN copy3 THEN threat OR drill ELSE threat OR fault END s3 FROM worlds;
CREATE VIEW history AS WITH RECURSIVE h AS (
  SELECT p.*, s.*, 0 minute, 0 recalled, 0 siren, 0 fear FROM plans p, screens s
  UNION ALL
  SELECT plan,wait,silent,threat,drill,fault,copy3,s12,s3,minute+1, drill AND minute+1>=3,
    NOT silent AND (siren OR (s12 AND s3 AND minute+1>=wait AND NOT (drill AND minute+1>=3))),
    fear OR (NOT silent AND (siren OR (s12 AND s3 AND minute+1>=wait AND NOT (drill AND minute+1>=3)))) FROM h WHERE minute<5)
  SELECT *, (s12 OR (s3 AND copy3)) + (s3 AND NOT copy3) origins FROM h;
CREATE VIEW officer AS SELECT a.plan,a.minute,a.threat,a.drill,a.fault,a.copy3, a.s12,a.s3, MIN(a.drill) OVER (PARTITION BY a.plan,a.minute,a.s12,a.s3,
  (SELECT group_concat(b.recalled) FROM history b WHERE b.plan=a.plan AND b.minute<=a.minute AND (b.threat,b.drill,b.fault,b.copy3)=(a.threat,a.drill,a.fault,a.copy3))) knows_drill FROM history a;
CREATE VIEW operator AS SELECT *, MIN(NOT knows_drill) OVER (PARTITION BY plan,minute,drill,s12,s3) knows_officer_does_not FROM officer;
"""
A="plan='as it was'"; LIT="s12 AND s3"; C=f"{A} AND minute=1 AND {LIT}"
ONE={ # question: what to test, where to look
 'w1':('threat',C),'w2':('origins=1',C+' AND copy3'),'w3':('origins=2',C),'w4':('origins=2',C+' AND NOT copy3'),'w5':('threat',C+' AND NOT copy3'),'w6':('origins=1',C),
 'w7':('fear',f"{A} AND minute=5 AND {LIT} AND copy3 AND drill AND NOT threat"),'w8':('fear',f"plan='wait 3' AND minute=5 AND {LIT} AND copy3 AND drill AND NOT threat"),
 'w9':('siren',f"plan='wait 3' AND minute=1 AND {LIT} AND threat"),'w10':('siren',f"plan='wait 3' AND minute=5 AND {LIT} AND threat"),
 'w11':('threat',f"{A} AND minute=2 AND NOT siren"),'w12':('threat',"plan='silent' AND minute=2"),'w17':('threat',f'{A} AND copy3 AND NOT copy3')}
KNOW={'w13':('knows_drill','officer',f'{A} AND minute=1 AND {LIT} AND drill'),'w14':('knows_drill','officer',f'{A} AND minute=3 AND {LIT} AND drill'),'w15':('knows_officer_does_not','operator',f'{A} AND minute=1 AND {LIT} AND drill')}
LEAST="SELECT MIN(wait) FROM (SELECT wait FROM history WHERE plan LIKE 'wait%' AND minute=5 AND drill AND NOT threat AND copy3 GROUP BY wait HAVING MAX(fear)=0)"
db=sqlite3.connect(':memory:'); db.executescript(SCHEMA); d=json.load(open('domains/warning.json')); want={q['id']:q['expect'] for q in d['questions']}; got={}
for i,(x,src,w) in {**{k:(a,'history',b) for k,(a,b) in ONE.items()},**KNOW}.items():
    lo,hi=db.execute(f'SELECT MIN({x}),MAX({x}) FROM {src} WHERE {w}').fetchone(); got[i]='contradiction' if lo is None else 'open' if lo!=hi else 'must' if lo else 'ruled out'
got['w16']=db.execute(LEAST).fetchone()[0]; got['w18']='no rule' # SQL raises an error about a missing column, which a person reads
bad={i:(got.get(i),want[i]) for i in want if got.get(i)!=want[i]}; size=lambda s:len(re.sub(r'\s+','',s))
sql=size(SCHEMA)+sum(size(a)+size(b) for a,b in ONE.values())+sum(size(a)+size(b)+size(c) for a,b,c in KNOW.values())+size(LEAST)
model=size(json.dumps({k:v for k,v in d.items() if k not in('about','questions')})); qs=sum(size(json.dumps({k:v for k,v in q.items() if k in('ask','evidence','change','least','known')})) for q in d['questions'])
print(f'hand-written SQL: {len(want)-len(bad)} of {len(want)} right {bad or ""}. {sql} characters. The data file: {model} for the model and {qs} for the questions, {model+qs} in all.')
