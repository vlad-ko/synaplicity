// Answers recorded from the engine at 2c76e4b, before rules could judge surviving evidence. Records without that option must keep
// every byte of every answer. To record again from another checkout, set SYNAPLICITY_SRC to its src folder and RECORD=1.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {test} from 'node:test';
import {pathToFileURL} from 'node:url';
import {examples,scope} from '../examples/catalog.mjs';

const src = process.env.SYNAPLICITY_SRC ? pathToFileURL(process.env.SYNAPLICITY_SRC + '/').href : new URL('../src/',import.meta.url).href;
const {reader,prepareClaims} = await import(src + 'query.mjs');
const {history,restore} = await import(src + 'history.mjs');
const expected = {
  catalog:'1461:907498af78138d2c380d9c50e70c7d633c3523609ea6a6078aa3efae20b30ed5',
  random:'55200:869b2adefadfed791d968e4d9402f64fb96a260b20d8d60470e40a3a8aca3c6a'
};

function collect(add, query, {dataset,path,records,start}) {
  const attempt = request => { try { add(query(request)); } catch (error) { add(error.message); } };
  const cuts = new Set([start,...records.map(r=>r.known).filter(t=>t>=start)]);
  for (const asOf of cuts) {
    const at = {dataset,path,asOf};
    attempt({...at,select:['id','kind','refs','rule','state']});
    attempt({...at,since:start});
    for (const {id} of records) {
      attempt({...at,record:id});
      attempt({...at,claim:id});
      attempt({...at,firstSupport:id});
      attempt({...at,readings:id});
      attempt({...at,select:['id','before','after','change'],without:id});
    }
  }
}
function recorder() {
  const hash = createHash('sha256');
  let count = 0;
  return {add:value=>{ hash.update(JSON.stringify(value)+'\n'); count++; },end:()=>count+':'+hash.digest('hex')};
}
function compare(name,value) {
  if (process.env.RECORD) console.log(name,value);
  else assert.equal(value,expected[name]);
}
function random(seed) {
  let x = seed;
  return n => {
    x = Math.imul(x^x>>>15,2246822519)+0x9e3779b9>>>0;
    const y = Math.imul(x^x>>>13,3266489917)>>>0;
    return ((y^y>>>16)>>>0)%n;
  };
}

test('every catalog answer is unchanged',()=>{
  const {add,end} = recorder(), resolve = scope(examples), query = reader(resolve);
  for (const key of examples) {
    const [dataset,path] = key.split('/');
    collect(add,query,{dataset,path,...resolve(dataset,path)});
  }
  compare('catalog',end());
});

test('random histories without the option answer, save and reopen as before',()=>{
  const {add,end} = recorder();
  const rules = new Map([['sum-1',v=>v.every(Number.isFinite)?v.reduce((a,b)=>a+b,0):null],['small-1',v=>v[0]<4?'small':null]]);
  for (let seed=1;seed<=150;seed++) {
    const r = random(seed), records = [], usable = [], claims = [], sources = [];
    for (let i=0;i<14;i++) {
      const id = 'r'+i, known = 1+Math.floor(i/3), roll = r(10), data = {by:'lab',text:id};
      const kind = roll<2?'claim':roll<6||!usable.length?'source':roll<9?'derived':'reading';
      const row = {id,kind,known,data};
      if (kind==='derived'||kind==='reading') row.refs = [...new Set(Array.from({length:1+r(3)},()=>usable[r(usable.length)]))];
      if (kind==='derived'&&r(2)) data.rule = ['sum-1','small-1','missing-1'][r(3)];
      if (kind==='source') {
        if (r(3)) data.value = r(9);
        if (sources.length&&!r(4)) data.retracts = sources[r(sources.length)];
      }
      if (kind!=='claim'&&claims.length&&r(3)) data[r(5)?'supports':'about'] = claims[r(claims.length)];
      records.push(row);
      if (kind==='claim') claims.push(id); else usable.push(id);
      if (kind==='source') sources.push(id);
    }
    const store = history('lab','tick'), revision = store.append({path:'main',parent:null,records});
    const again = restore(JSON.parse(JSON.stringify(store)));
    add(store.toJSON());
    add(store.withdrawals(revision,9));
    collect(add,again.query(revision,{rules}),{dataset:'lab',path:'main',records,start:1});
    const compareClaims = prepareClaims(store.view(revision,{rules}),9);
    for (let k=0;k<6;k++) add(compareClaims({without:sources.filter(()=>r(2))}));
  }
  compare('random',end());
});
