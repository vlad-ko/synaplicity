import {DatabaseSync} from 'node:sqlite';
import {parseSpace} from './space-language.mjs';

// A node partitions [0, size) into runs [previousEnd, end) with a shared child.
// 0 rejects every suffix, 1 accepts the empty suffix. Other IDs are immutable.
function fold(runs, count) {
  let lo = 0, total = 0n;
  for (const [end, child] of runs) {
    total += BigInt(end - lo) * count(child);
    lo = end;
  }
  return total;
}

function append(out, end, child) {
  const tail = out.at(-1);
  if (tail && tail[1] === child) tail[0] = end;
  else out.push([end, child]);
}

// Split only at the boundaries of the predicate. Reuse the rest verbatim.
function rewrite(runs, [lo, hi], edit) {
  const out = [];
  let start = 0;
  for (const [end, child] of runs) {
    if (end <= lo || start >= hi) append(out, end, child);
    else {
      if (start < lo) append(out, lo, child);
      append(out, Math.min(end, hi), edit(child));
      if (end > hi) append(out, end, child);
    }
    start = end;
  }
  return out;
}

function index(db) {
  const get = db.prepare('SELECT runs, total FROM sp_nodes WHERE id=?');
  const find = db.prepare('SELECT id FROM sp_nodes WHERE level=? AND runs=?');
  const insert = db.prepare('INSERT INTO sp_nodes(level,runs,total) VALUES(?,?,?)');
  return function snapshot() {
    const cache = new Map([[0,{total:0n}],[1,{total:1n}]]);
    function load(id) {
      if (!cache.has(id)) {
        const row = get.get(id);
        cache.set(id,{runs:JSON.parse(row.runs),total:BigInt(row.total)});
      }
      return cache.get(id);
    }
    function intern(level, runs) {
      if (runs.length === 1 && runs[0][1] === 0) return 0;
      const key = JSON.stringify(runs);
      const existing = find.get(level,key);
      if (existing) return existing.id;
      const total = fold(runs, child => load(child).total);
      const id = insert.run(level,key,String(total)).lastInsertRowid;
      cache.set(id,{runs,total});
      return id;
    }
    return {load,intern};
  };
}

function intervals(dims, filters) {
  const ranges = dims.map(([,size]) => [0,size]);
  let last = -1;
  for (const [name,op,n] of filters) {
    const k = dims.findIndex(([key]) => key === name);
    if (k < 0) throw new Error('Unknown dimension ' + name);
    const r = ranges[k];
    if (op === '=' || op === '>=') r[0] = Math.max(r[0],n);
    if (op === '>') r[0] = Math.max(r[0],n+1);
    if (op === '<') r[1] = Math.min(r[1],n);
    if (op === '=' || op === '<=') r[1] = Math.min(r[1],n+1);
    last = Math.max(k,last);
  }
  return {ranges,last,empty:ranges.some(([lo,hi]) => lo >= hi)};
}

function evaluate(store, root, dims, request) {
  const {load,intern} = store;
  const {ranges,last,empty} = intervals(dims,request.filters);
  // Every nonterminal has one fixed depth. One predicate applies to all its visits.
  const counts = new Map(), edits = new Map();
  function matches(id,k) {
    if (!id || empty) return 0n;
    if (k > last) return load(id).total;
    if (counts.has(id)) return counts.get(id);
    const [lo,hi] = ranges[k];
    let total = 0n, start = 0;
    for (const [end,child] of load(id).runs) {
      const width = Math.min(hi,end) - Math.max(lo,start);
      if (width > 0) total += BigInt(width) * matches(child,k+1);
      start = end;
      if (end >= hi) break;
    }
    counts.set(id,total);
    return total;
  }
  function exclude(id,k) {
    if (empty) return id;
    if (!id || k > last) return 0;
    if (!edits.has(id)) {
      const runs = rewrite(load(id).runs,ranges[k],child => exclude(child,k+1));
      edits.set(id,intern(k,runs));
    }
    return edits.get(id);
  }
  const rows = [], values = [];
  function visit(id,k) {
    if (!id || empty) return;
    if (id === 1) {
      rows.push(Object.fromEntries(dims.map(([name],i) => [name,values[i]])));
      return;
    }
    const [lo,hi] = ranges[k];
    let start = 0;
    for (const [end,child] of load(id).runs) {
      if (end > lo && start < hi && matches(child,k+1)) {
        for (let v = Math.max(lo,start); v < Math.min(hi,end); v++) {
          values[k] = v;
          visit(child,k+1);
          if (rows.length >= request.limit) return;
        }
      }
      start = end;
      if (end >= hi) break;
    }
  }
  if (request.kind === 'rows') {
    visit(root,0);
    return {rows};
  }
  if (request.kind === 'count') return {count:matches(root,0)};
  const before = load(root).total;
  const next = request.kind === 'preview' ? root : exclude(root,0);
  const after = request.kind === 'preview' ? before - matches(root,0) : load(next).total;
  return {next,affected:before-after,remaining:after};
}

export function openSpaces(filename = ':memory:') {
  const db = new DatabaseSync(filename);
  let snapshot;
  try {
    db.exec(`
      PRAGMA busy_timeout=3000;
      PRAGMA journal_mode=WAL;
      PRAGMA synchronous=FULL;
      CREATE TABLE IF NOT EXISTS sp_spaces(name TEXT PRIMARY KEY,dims TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS sp_nodes(
        id INTEGER PRIMARY KEY,level INTEGER,runs TEXT,total TEXT,UNIQUE(level,runs));
      INSERT OR IGNORE INTO sp_nodes VALUES(0,-1,'[]','0'),(1,-2,'[]','1');
      CREATE TABLE IF NOT EXISTS sp_versions(
        name TEXT REFERENCES sp_spaces,version INTEGER,root INTEGER REFERENCES sp_nodes,
        statement TEXT NOT NULL,PRIMARY KEY(name,version));
    `);
    snapshot = index(db);
  } catch (error) { db.close(); throw error; }
  const latest = db.prepare('SELECT version,root,dims FROM sp_versions JOIN sp_spaces USING(name) WHERE name=? ORDER BY version DESC LIMIT 1');
  const past = db.prepare('SELECT version,root,dims FROM sp_versions JOIN sp_spaces USING(name) WHERE name=? AND version=?');
  const publish = db.prepare('INSERT INTO sp_versions VALUES(?,?,?,?)');
  function execute(sql) {
    const q = parseSpace(sql);
    const {name,kind} = q;
    const write = kind === 'create' || kind === 'exclude';
    if (write) db.exec('BEGIN IMMEDIATE');
    try {
      const store = snapshot();
      let result;
      if (kind === 'create') {
        db.prepare('INSERT INTO sp_spaces VALUES(?,?)').run(name,JSON.stringify(q.dims));
        let root = 1;
        for (let k = q.dims.length-1; k >= 0; k--) {
          root = store.intern(k,[[q.dims[k][1],root]]);
        }
        publish.run(name,0,root,sql);
        result = {version:0,count:store.load(root).total};
      } else {
        // Old nodes never change, so a single root pins the whole read.
        const view = q.version === undefined ? latest.get(name) : past.get(name,q.version);
        if (!view) throw new Error('Unknown space or version');
        const {next,...data} = evaluate(store,view.root,JSON.parse(view.dims),q);
        const version = view.version + Number(write);
        if (write) publish.run(name,version,next,sql);
        result = {version,...data};
      }
      if (write) db.exec('COMMIT');
      return result;
    } catch (error) {
      if (write && db.isTransaction) db.exec('ROLLBACK');
      throw error;
    }
  }
  return {execute,close:() => db.close()};
}
