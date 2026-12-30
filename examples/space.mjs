import {openSpaces} from '../src/space.mjs';

const db = openSpaces();
try {
  const update = 'INSERT INTO choices EXCLUDE WHERE a < 50 AND b < 34';
  for (const sql of [
    'CREATE SPACE choices (a RANGE(100), b RANGE(100), c RANGE(10000000))',
    'EXPLAIN IMPACT ' + update,
    update,
    'SELECT COUNT(*) FROM choices AS OF VERSION 0',
    'SELECT COUNT(*) FROM choices WHERE a = 42',
    'SELECT * FROM choices WHERE a = 42 AND c = 7 LIMIT 3'
  ]) {
    console.log(sql);
    console.log(db.execute(sql));
  }
} finally {
  db.close();
}
