import {DatabaseSync} from 'node:sqlite';
import {openBackend} from './backend.mjs';

export function openHistory(filename, dataset, unit) {
  const db = new DatabaseSync(filename);
  function transaction(work) {
    db.exec('BEGIN IMMEDIATE');
    try {
      const result = work();
      db.exec('COMMIT');
      return result;
    } catch (error) {
      db.exec('ROLLBACK');
      throw error;
    }
  }
  try {
    const backend = openBackend({
      transaction,
      scan(after,visit) {
        const select=db.prepare('SELECT * FROM history_commits WHERE revision > ? ORDER BY revision');
        for(const row of select.iterate(after))
          visit(row.revision,{path:row.path,parent:row.parent,records:JSON.parse(row.records)});
      },
      insert(revision,{path,parent,records}) {
        db.prepare('INSERT INTO history_commits VALUES(?,?,?,?)')
          .run(revision,path,parent,JSON.stringify(records));
      },
      close:()=>db.close()
    },dataset,unit);
    db.exec('PRAGMA busy_timeout=3000');
    transaction(() => {
      db.exec(`CREATE TABLE IF NOT EXISTS history_meta (
        singleton INTEGER PRIMARY KEY CHECK (singleton=1),
        version INTEGER NOT NULL, dataset TEXT NOT NULL, unit TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS history_commits (
        revision INTEGER PRIMARY KEY, path TEXT NOT NULL,
        parent INTEGER REFERENCES history_commits(revision), records TEXT NOT NULL);`);
      db.prepare('INSERT OR IGNORE INTO history_meta VALUES(1,1,?,?)').run(dataset,unit);
      const meta = db.prepare('SELECT * FROM history_meta WHERE singleton=1').get();
      if (meta.version !== 1 || meta.dataset !== dataset || meta.unit !== unit)
        throw new Error('History metadata mismatch');
    });
    return backend;
  } catch (error) {
    db.close();
    throw error;
  }
}
