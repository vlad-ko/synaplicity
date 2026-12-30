import {openSpaces} from './src/space.mjs';

const [file,...statements] = process.argv.slice(2);
if (!file || !statements.length) {
  console.error('Usage: node space.mjs FILE "statement" ["statement" ...]');
  process.exitCode = 1;
} else {
  let db;
  try {
    db = openSpaces(file);
    for (const sql of statements) {
      const result = db.execute(sql);
      console.log(JSON.stringify(result,(_,v) => typeof v === 'bigint' ? String(v) : v));
    }
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  } finally {
    db?.close();
  }
}
