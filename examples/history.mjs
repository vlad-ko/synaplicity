import {openHistory} from '../src/sqlite.mjs';
import {scope,examples} from './catalog.mjs';
import {parse} from '../src/language.mjs';

const [file,command] = process.argv.slice(2);
if (!file || !command) throw Error('Supply a file and either init or a quoted query');
const source = scope(examples);
const main = source('depot','main');
const db = openHistory(file,'depot',main.unit);
try {
  if (command === 'init') {
    if (db.load().size) throw Error('Choose an empty history');
    const records = main.records.filter(r=>r.known<=45);
    const parent = db.append({path:'main',parent:null,records});
    for (const path of ['fast-clock','on-time']) {
      db.append({path,parent,records:source('depot',path).records.slice(records.length)});
    }
    db.append({path:'main',parent,records:main.records.slice(records.length)});
    console.log('Saved four revisions. Both clock settings start from revision 1.');
  } else {
    const request = parse(command);
    const store = db.load();
    const revision = store.head(request.path);
    if (!revision) throw Error('Unavailable in this view');
    const query = store.query(revision,{rules:main.rules});
    console.log(JSON.stringify(query(request),null,2));
  }
} finally {
  db.close();
}
