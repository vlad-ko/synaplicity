import {DatabaseSync} from 'node:sqlite';
import {history} from '../../src/history.mjs';
import {prepareClaims} from '../../src/query.mjs';

export function direct(batches) {
  return {read({pin, at, hide, omit}) {
    const dead = new Set(omit), ok = new Set(), rows = [], routes = [];
    while (pin) {
      const batch = batches[pin-1];
      rows.unshift(...batch.records);
      pin = batch.parent;
    }
    for (let i=rows.length-1; i>=0; --i) {
      const r = rows[i];
      if (r.known <= at && r.data.retracts && !dead.has(r.id)) dead.add(r.data.retracts);
    }
    for (const r of rows) {
      if (r.known > at || r.id === hide || dead.has(r.id)) continue;
      if (r.refs && !r.refs.every(id=>ok.has(id))) continue;
      ok.add(r.id);
      if (r.data.supports) routes.push(r.id);
    }
    return routes.sort();
  }};
}

export function relational(batches) {
  const db = new DatabaseSync(':memory:');
  db.exec(`CREATE TABLE rev(n INTEGER PRIMARY KEY,parent);
    CREATE TABLE facts(id TEXT PRIMARY KEY,n,t,target,route);
    CREATE TABLE edge(id,src,PRIMARY KEY(id,src));
    CREATE INDEX bysource ON edge(src);
    CREATE INDEX byrev ON facts(n);`);
  const rev=db.prepare('INSERT INTO rev VALUES(?,?)');
  const add=db.prepare('INSERT INTO facts VALUES(?,?,?,?,?)');
  const link=db.prepare('INSERT INTO edge VALUES(?,?)');
  db.exec('BEGIN');
  batches.forEach(({parent,records},i)=>{
    rev.run(i+1,parent);
    for (const r of records) {
      add.run(r.id,i+1,r.known,r.data.retracts??null,Number(!!r.data.supports));
      for (const src of r.refs??[]) link.run(r.id,src);
    }
  });
  db.exec('COMMIT');
  // This fixture permits a withdrawal and one reversal, no deeper nesting.
  const query=db.prepare(`WITH RECURSIVE
    path(n) AS (SELECT $pin UNION ALL SELECT parent FROM rev JOIN path USING(n)
                WHERE parent IS NOT NULL),
    live AS MATERIALIZED (SELECT facts.* FROM facts JOIN path USING(n) WHERE t <= $at),
    blocked(id) AS (
      SELECT $hide UNION SELECT value FROM json_each($omit)
      UNION SELECT f.target FROM live f WHERE f.target IS NOT NULL
        AND NOT EXISTS (SELECT 1 FROM live g WHERE g.target=f.id)),
    bad(id) AS (SELECT id FROM blocked UNION SELECT e.id FROM edge e JOIN bad b ON e.src=b.id)
    SELECT id FROM live WHERE route=1 AND id NOT IN (SELECT id FROM bad) ORDER BY id`);
  return {read({pin,at,hide,omit}) {
    return query.all({pin,at,hide,omit:JSON.stringify(omit)}).map(r=>r.id);
  },close:()=>db.close()};
}

export function synaplicity(batches) {
  const file=history('trial','step');
  for (const b of batches) file.append(b);
  return {read({pin,at,hide,omit}) {
    const view=file.view(pin,{allow:id=>id!==hide});
    const without=[...new Set([...file.withdrawals(pin,at),...omit])];
    return prepareClaims(view,at)({without}).rows[0].after.via.slice().sort();
  }};
}
