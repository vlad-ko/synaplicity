// Five people have keys. Who is unaccounted for? Setting evidence aside can answer that question differently in both directions.
// Run: node examples/surviving.mjs
import {history} from '../src/history.mjs';

const item = (id,kind,text,refs,options={}) =>
  ({id,kind,known:1,...(refs ? {refs} : {}),data:{text,by:'Case file',...options}});
const judged = (rule,options={}) => ({rule,inputs:'surviving',...options});

// The application owns these meanings. The engine only hands each rule the inputs and their current status.
export const rules = new Map([
  // The first input says who holds a key. Every other input is an alibi.
  ['unaccounted-1',{inputs:'surviving',apply([key,...alibis]) {
    if (key.status !== 'supported') return {status:'unsupported'};
    return {status:alibis.some(a => a.status === 'supported') ? 'false' : 'supported'};
  }}],
  ['only-one-1',{inputs:'surviving',apply(people) {
    const left = people.filter(p => p.status === 'supported');
    if (people.every(p => p.status === 'unsupported')) return {status:'unsupported'};
    return left.length === 1 ? {status:'supported',value:left[0].id} : {status:'false',value:left.length};
  }}]
]);

const people = {ada:['gate'],ben:['lift'],cy:['cafe'],dee:['locker','interview'],eve:[]};
export const records = [
  item('sole','claim','Exactly one key holder is unaccounted for.'),
  item('keys','source','Ada, Ben, Cy, Dee and Eve hold keys.'),
  item('clock','source','The station clock was right.'),
  item('interview','source','Dee was live on air.'),
  ...['gate','lift','cafe','locker'].map(id => item(id,'derived','The '+id+' record, timed by the station clock.',['clock'])),
  ...Object.entries(people).map(([name,alibis]) =>
    item('out-'+name,'derived',name+' is unaccounted for.',['keys',...alibis],judged('unaccounted-1'))),
  item('one','derived','Only one person is left.',Object.keys(people).map(name => 'out-'+name),
    judged('only-one-1',{supports:'sole'}))
];

export function ask(without) {
  const store = history('vault','minute');
  const query = store.query(store.append({path:'main',parent:null,records}),{rules});
  return query({dataset:'vault',path:'main',asOf:1,select:['id','before','after','change'],without}).rows;
}

if (import.meta.main) for (const without of ['clock','interview','keys']) {
  console.log('\nSet aside: '+without);
  for (const row of ask(without)) if (/^(out-|sole)/.test(row.id))
    console.log('  '+row.id.padEnd(8),(row.before.status+' -> '+row.after.status).padEnd(26),row.change);
}
