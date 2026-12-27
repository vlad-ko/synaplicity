import {DatabaseSync} from 'node:sqlite';
import {history} from './history.mjs';

export function openHistory(filename, dataset, unit) {
  let cache = history(dataset,unit);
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
  } catch (error) {
    db.close();
    throw error;
  }

  function load(store) {
    const select = db.prepare('SELECT * FROM history_commits WHERE revision > ? ORDER BY revision');
    for (const row of select.iterate(store.size)) {
      const revision = store.append({path:row.path,parent:row.parent,records:JSON.parse(row.records)});
      if (row.revision !== revision) throw new Error('Missing history revision');
    }
    return store;
  }
  function append(commit) {
    try {
      return transaction(() => {
        // Refresh under the writer lock before checking the caller's parent.
        load(cache);
        const revision = cache.append(commit);
        const {path,parent,records} = cache.commit(revision);
        db.prepare('INSERT INTO history_commits VALUES(?,?,?,?)')
          .run(revision,path,parent,JSON.stringify(records));
        return revision;
      });
    } catch (error) {
      cache = history(dataset,unit);
      throw error;
    }
  }
  return Object.freeze({load:()=>load(history(dataset,unit)),append,close:()=>db.close()});
}
