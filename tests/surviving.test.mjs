import assert from 'node:assert/strict';
import {mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {test} from 'node:test';
import {history,restore} from '../src/history.mjs';
import {prepareMinimum} from '../src/minimum.mjs';
import {prepareClaims,reader} from '../src/query.mjs';
import {openHistory} from '../src/sqlite.mjs';
import {tool} from '../src/tool.mjs';
import {ask} from '../examples/surviving.mjs';

const d = (text,more={}) => ({by:'lab',text,...more});
const source = (id,value,known=1,more={}) => ({id,kind:'source',known,data:d(id,{...(value === undefined ? {} : {value}),...more})});
const claim = id => ({id,kind:'claim',known:1,data:d(id)});
const judged = (id,refs,rule,more={},known=1) => ({id,kind:'derived',known,refs,data:d(id,{rule,inputs:'surviving',...more})});
const plain = (id,refs,more={}) => ({id,kind:'derived',known:1,refs,data:d(id,more)});
// Values are "slow/all". At least one in ten must be slow.
const share = {inputs:'surviving',apply(inputs) {
  let slow = 0, all = 0;
  for (const {status,value} of inputs) if (status === 'supported') {
    const [a,b] = value.split('/').map(Number);
    slow += a; all += b;
  }
  return all ? {status:slow*10 >= all ? 'supported' : 'false',value:slow+'/'+all} : {status:'unsupported'};
}};
const rules = new Map([['share-1',share]]);
function load(records,registry=rules) {
  const store = history('lab','tick'), revision = store.append({path:'main',parent:null,records});
  return {store,revision,query:store.query(revision,{rules:registry}),compare:prepareClaims(store.view(revision,{rules:registry}),9)};
}
const pick = (rows,id) => rows.find(row => row.id === id);
const states = (query,without) => query({dataset:'lab',path:'main',asOf:9,without,select:['id','before','after','change']}).rows;

test('setting evidence aside reveals one person and hides another conclusion',()=>{
  const status = without => Object.fromEntries(ask(without).map(r => [r.id,r.change]));
  const clock = status('clock');
  assert.deepEqual(['ada','ben','cy','dee','eve'].map(n => clock['out-'+n]),['gained','gained','gained','unchanged','unchanged']);
  assert.equal(clock.sole,'lost');
  assert.equal(status('interview').sole,'unchanged');
  const keys = ask('keys');
  assert.equal(pick(keys,'out-ada').before.status,'false');
  assert.equal(pick(keys,'out-ada').after.status,'unsupported');
  assert.equal(pick(keys,'out-ada').change,'changed');
  assert.equal(pick(keys,'sole').change,'lost');
});

test('eleven readings: a conclusion appears, then there is nothing left to judge',()=>{
  const {query,compare} = load([claim('slow'),source('a','1/10'),source('b','0/1'),judged('s',['a','b'],'share-1',{supports:'slow'})]);
  const rows = states(query,'b');
  assert.deepEqual(pick(rows,'s'),{id:'s',change:'gained',
    before:{status:'false',via:['a','b'],value:'1/11',inactive:[]},
    after:{status:'supported',via:['a'],value:'1/10',inactive:['b']}});
  assert.equal(pick(rows,'slow').change,'gained');
  assert.deepEqual(pick(rows,'slow').before,{status:'unsupported',via:[],value:null});
  assert.equal(pick(states(query,'a'),'s').after.status,'false');
  assert.deepEqual(compare({without:['a','b']}).rows.map(r => [r.after.status,r.change]),[['unsupported','unchanged']]);
  assert.equal(pick(states(load([source('a','1/10'),judged('s',['a'],'share-1')]).query,'a'),'s').after.status,'unsupported');
});

test('an open input leaves the answer open unless the rule can judge it',()=>{
  const any = apply => ({inputs:'surviving',open:'judge',apply});
  const registry = new Map([['share-1',share],
    ['maybe-1',{inputs:'surviving',apply:() => ({status:'unknown'})}],
    ['any-1',any(inputs => ({status:inputs.some(i => i.status === 'supported') ? 'supported' :
      inputs.some(i => ['unknown','needs-review'].includes(i.status)) ? 'unknown' : 'false'}))]]);
  const {query} = load([claim('c'),claim('c2'),source('a','1/2'),{id:'note',kind:'reading',known:1,refs:['a'],data:d('note')},
    judged('m',['a'],'maybe-1',{supports:'c'}),judged('strict',['a','note'],'share-1'),judged('strict2',['a','m'],'share-1'),
    judged('kind',['a','note'],'any-1'),judged('kind2',['m'],'any-1'),plain('both',['a','m'],{supports:'c2'})],registry);
  const rows = states(query,'a'), before = id => pick(rows,id).before.status;
  assert.deepEqual(['m','c','strict','strict2','kind','kind2','both','c2'].map(before),
    ['unknown','unknown','needs-review','unknown','supported','unknown','unknown','unknown']);
});

test('a rule and its record must agree on how inputs are judged',()=>{
  const legacy = new Map([['share-1',() => true]]);
  const records = [source('a','1/2'),judged('new',['a'],'share-1'),plain('old',['a'],{rule:'share-1'})];
  const read = registry => states(load(records,registry).query,'a').map(r => r.before.status);
  assert.deepEqual(read(rules),['supported','supported','needs-review']);
  assert.deepEqual(read(legacy),['supported','needs-review','supported']);
  assert.deepEqual(read(new Map()),['supported','needs-review','needs-review']);
});

test('reject malformed options and answers',()=>{
  const bad = [judged('x',['a'],null),judged('x',['a'],'share-1',{inputs:'some'}),judged('x',[],'share-1'),
    {...source('x'),data:d('x',{inputs:'surviving'})},judged('x',['x'],'share-1')];
  for (const row of bad) {
    const store = history('lab','tick');
    assert.throws(() => store.append({path:'main',parent:null,records:[source('a','1/2'),row]})); // refused before it is saved
    assert.equal(store.size,0);
  }
  for (const result of [null,true,{status:'withheld'},{status:'supported',value:{}},{status:'supported',value:NaN}])
    assert.throws(() => states(load([source('a'),judged('x',['a'],'r')],new Map([['r',{inputs:'surviving',apply:() => result}]])).query,'a'),/Invalid host snapshot/);
  const meddle = new Map([['r',{inputs:'surviving',apply(inputs) { inputs[0].status = 'false'; return {status:'supported'}; }}]]);
  assert.throws(() => states(load([source('a'),judged('x',['a'],'r')],meddle).query,'a'),TypeError);
  assert.throws(() => prepareMinimum(load([claim('c'),source('a','1/2'),judged('x',['a'],'share-1',{supports:'c'})]).store.view(1,{rules}),9)({claim:'c'}),
    /explicit positive dependencies/);
});

test('a hidden input hides the whole judgment instead of being judged as absent',()=>{
  const {store,revision} = load([source('a','1/10'),source('b','0/1'),judged('s',['a','b'],'share-1')]);
  const query = store.query(revision,{rules,allow:id => id !== 'b'});
  assert.deepEqual(query({dataset:'lab',path:'main',asOf:9,select:['id','state']}).rows.map(r => r.id),['a']);
});

test('overlapping corrections, restoration, forks and reopening keep every past answer',()=>{
  const dir = mkdtempSync(join(tmpdir(),'surviving-'));
  try {
    // Service 299 from issue 53. A muted release hides the slow readings.
    let db = openHistory(join(dir,'h.sqlite'),'lab','tick');
    const notice = (id,target,known) => source(id,undefined,known,{retracts:target});
    const at = [db.append({path:'main',parent:null,records:[claim('slow'),source('build-99','80/400'),source('build-0','0/600'),
      judged('s',['build-99','build-0'],'share-1',{supports:'slow'})]})];
    const save = (...records) => at.push(db.append({path:'main',parent:at.at(-1),records}));
    save(notice('n1','build-0',2));                 // first correction
    save(notice('n2','build-0',3));                 // a second one covers the same release
    save(notice('r1','n1',4));                      // lift the first. The second still holds
    save(notice('r2','n2',5));                      // lift the second
    save(notice('n3','build-99',6),notice('n4','build-0',6));
    const fork = db.append({path:'what-if',parent:at[1],records:[notice('f1','build-99',7)]});
    const answers = store => [...at,fork].map(revision => {
      const without = store.withdrawals(revision,9).filter(id => id.startsWith('build'));
      const row = prepareClaims(store.view(revision,{rules}),9)({without}).rows[0];
      return [row.after.status,row.change];
    });
    const want = [['unsupported','unchanged'],['supported','gained'],['supported','gained'],['supported','gained'],
      ['unsupported','unchanged'],['unsupported','unchanged'],['unsupported','unchanged']];
    assert.deepEqual(answers(db.load()),want);
    const packet = JSON.parse(JSON.stringify(db.load()));
    db.close();
    db = openHistory(join(dir,'h.sqlite'),'lab','tick');
    assert.deepEqual(answers(db.load()),want);
    assert.deepEqual(answers(restore(packet)),want);
    db.close();
  } finally { rmSync(dir,{recursive:true}); }
});

test('late evidence joins through a new edition of the judgment',()=>{
  // Inputs are fixed when a record is written. A new edition takes the wider evidence and the old one is withdrawn.
  const edition = {inputs:'surviving',apply:([gate,...rest]) => gate.status === 'supported' ? share.apply(rest) : {status:'unsupported'}};
  const registry = new Map([['edition-1',edition]]), store = history('lab','tick');
  const first = store.append({path:'main',parent:null,records:[claim('slow'),source('e1'),source('a','20/100'),judged('s1',['e1','a'],'edition-1',{supports:'slow'})]});
  const second = store.append({path:'main',parent:first,records:[source('late','0/900',2),source('e2',undefined,2),
    judged('s2',['e2','a','late'],'edition-1',{supports:'slow'},2),source('done',undefined,2,{retracts:'e1'})]});
  const status = revision => prepareClaims(store.view(revision,{rules:registry}),9)({without:store.withdrawals(revision,9)}).rows[0].after.status;
  assert.deepEqual([status(first),status(second),status(first)],['supported','unsupported','supported']);
});

// Written from the documented meanings, recursively and without the engine's order, index or cache.
function separate(records,registry,without) {
  const rows = new Map(records.map(r => [r.id,r])), memo = new Map();
  const supporters = id => records.filter(r => r.data.supports === id).map(r => r.id);
  function look(id) {
    if (memo.has(id)) return memo.get(id);
    const {kind,refs = [],data} = rows.get(id);
    const ids = kind === 'claim' ? supporters(id) : refs, inputs = ids.map(look), has = s => inputs.some(i => i.status === s);
    const live = ids.filter((x,i) => inputs[i].status === 'supported');
    let out = {status:'supported',value:data.value ?? null,live};
    if (without.has(id)) out = {status:'withheld',value:null,live:[]};
    else if (kind === 'claim') out = {value:null,live,status:live.length ? 'supported' : has('needs-review') ? 'needs-review' : has('unknown') ? 'unknown' : ids.length ? 'unsupported' : 'unresolved'};
    else if (kind === 'reading') out = {status:'needs-review',value:null,live:[]};
    else if (kind === 'derived' && data.inputs) {
      const rule = registry.get(data.rule), open = has('needs-review') ? 'needs-review' : has('unknown') ? 'unknown' : null;
      if (typeof rule !== 'object') out = {status:'needs-review',value:null,live};
      else if (open && rule.open !== 'judge') out = {status:open,value:null,live};
      else { const r = rule.apply(ids.map((x,i) => ({id:x,status:inputs[i].status,value:inputs[i].value}))); out = {status:r.status,value:r.value ?? null,live}; }
    } else if (kind === 'derived') {
      const fails = inputs.some(i => !['supported','unknown','needs-review'].includes(i.status));
      if (has('needs-review')) out = {status:'needs-review',value:null,live:[]};
      else if (fails) out = {status:'unsupported',value:null,live:[]};
      else if (has('unknown')) out = {status:'unknown',value:null,live:[]};
      else if (data.rule) { const v = registry.get(data.rule)(inputs.map(i => i.value)); out = v === null ? {status:'unsupported',value:null,live:[]} : {status:'supported',value:v,live}; }
    }
    memo.set(id,out);
    return out;
  }
  return look;
}
function named(before,after) { // the change a reader should be told about
  const was = before.status === 'supported', is = after.status === 'supported';
  if (after.status === 'withheld') return 'withheld';
  if (is && !was) return 'gained';
  if (before.status === 'needs-review' || after.status === 'needs-review')
    return JSON.stringify(before) === JSON.stringify(after) ? null : 'review'; // a touched row may also say review when nothing moved
  if (was && !is) return 'lost';
  if (!was) return before.status === after.status && before.value === after.value ? 'unchanged' : 'changed';
  const left = before.live.filter(x => !after.live.includes(x)).length, joined = after.live.filter(x => !before.live.includes(x)).length;
  return left && joined ? 'changed' : left ? 'fewer-routes' : joined ? 'more-routes' : before.value === after.value ? 'unchanged' : 'changed';
}
function random(seed) {
  let x = seed;
  return n => { x = Math.imul(x^x>>>15,2246822519)+0x9e3779b9>>>0; const y = Math.imul(x^x>>>13,3266489917)>>>0; return ((y^y>>>16)>>>0)%n; };
}

test('random networks match a separately written evaluator, with old and new rules feeding each other',()=>{
  const live = inputs => inputs.filter(i => i.status === 'supported');
  const on = (inputs,ok,value=null) => ({status:ok ? 'supported' : 'false',value});
  const registry = new Map([
    ['none-1',{inputs:'surviving',apply:i => on(i,!live(i).length)}],
    ['one-1',{inputs:'surviving',apply:i => on(i,live(i).length === 1,live(i)[0]?.id ?? null)}],
    ['two-1',{inputs:'surviving',apply:i => live(i).length ? on(i,live(i).length > 1,live(i).length) : {status:'unsupported'}}],
    ['last-1',{inputs:'surviving',apply:i => { const x = live(i).at(-1); return x ? on(i,Number(x.value) > 4,x.value) : {status:'unsupported'}; }}],
    ['open-1',{inputs:'surviving',open:'judge',apply:i => live(i).length ? on(i,true) : {status:i.some(x => ['unknown','needs-review'].includes(x.status)) ? 'unknown' : 'false'}}],
    ['odd-1',{inputs:'surviving',apply:i => live(i).length%2 ? on(i,true) : {status:'unknown'}}],
    ['sum-1',v => v.every(Number.isFinite) ? v.reduce((a,b) => a+b,0) : null]
  ]);
  const seen = {}, statuses = {};
  for (let seed=1;seed<=400;seed++) {
    const r = random(seed), records = [claim('c0'),claim('c1')], usable = [], sources = [];
    for (let i=0;i<16;i++) {
      const id = 'r'+i, roll = i < 4 ? 0 : r(12), refs = roll < 4 ? null : [...new Set(Array.from({length:1+r(4)},() => usable[r(usable.length)]))];
      const row = roll < 4 ? source(id,r(9)) : roll < 9 ? judged(id,refs,['none-1','one-1','two-1','last-1','open-1','odd-1','gone-1'][r(7)]) :
        roll < 11 ? plain(id,refs,r(2) ? {rule:'sum-1'} : {}) : {id,kind:'reading',known:1,refs,data:d(id)};
      if (r(3)) row.data.supports = 'c'+r(2);
      records.push(row); usable.push(id); if (row.kind === 'source') sources.push(id);
    }
    const {store,revision,compare} = load(records,registry), full = reader(() => store.view(revision,{rules:registry}),{fullScan:true});
    const base = separate(records,registry,new Set()), fast = store.query(revision,{rules:registry});
    for (const {id:without} of records) {
      const after = separate(records,registry,new Set([without])), rows = states(fast,without);
      assert.deepEqual(rows,states(full,without));
      for (const row of rows) {
        const [b,a] = [base(row.id),after(row.id)];
        assert.deepEqual([row.before.status,row.before.value,row.before.via],[b.status,b.value,b.live],'seed '+seed+' '+row.id);
        assert.deepEqual([row.after.status,row.after.value,row.after.via],[a.status,a.value,a.live],'seed '+seed+' '+row.id+' without '+without);
        const want = named(b,a);
        if (want) assert.equal(row.change,want,'seed '+seed+' '+row.id+' without '+without);
        else assert(['review','unchanged'].includes(row.change));
        seen[row.change] = (seen[row.change] ?? 0)+1; statuses[a.status] = 1;
      }
    }
    for (let k=0;k<8;k++) { // several sources at once, in any order, with repeats
      const without = sources.filter(() => r(2)), after = separate(records,registry,new Set(without));
      for (const row of compare({without:[...without,...without.toReversed()]}).rows)
        assert.deepEqual([row.after.status,row.after.via],[after(row.id).status,after(row.id).live]);
    }
  }
  const projection = tool.outputSchema.else.properties.rows.items.properties;
  assert.deepEqual(Object.keys(seen).sort(),[...projection.change.enum].sort());
  for (const status of Object.keys(statuses)) assert(projection.after.properties.status.enum.includes(status));
});

test('the telemetry workload finds every hidden service on 300 services with two builds each',()=>{
  const records = [], truth = new Map(), N = 300;
  for (let s=0;s<N;s++) for (let w=0;w<2;w++) records.push(claim('c'+s+'-'+w));
  for (let s=0;s<N;s++) for (let b=0;b<10;b++) {
    const main = s%100, next = (main+1)%100, rate = (Math.floor(s/100)+main+b)%5 ? 2 : 20, parts = [[main,400,4*rate],[next,600,next%2 ? 6*rate : 0]];
    const ids = parts.map(([build,n,slow]) => { const id = 's'+s+'-'+b+'-'+build; records.push(source(id,slow+'/'+n)); return id; });
    records.push(judged('j'+s+'-'+b,ids,'share-1'));
    for (const [w,lo,hi] of [[0,0,5],[1,4,9]]) if (b >= lo && b <= hi) {
      records.push(plain('v'+s+'-'+b+'-'+w,['j'+s+'-'+b],{supports:'c'+s+'-'+w}));
      const key = 'c'+s+'-'+w; truth.set(key,[...(truth.get(key) ?? []),{b,parts}]);
    }
  }
  const {compare} = load(records), total = {};
  for (const limit of [1,10,100]) {
    const gone = (b,build) => (b === 4 || b === 5) && build < limit;
    const holds = (list,drop) => list.some(({b,parts}) => { const kept = parts.filter(([build]) => !(drop && gone(b,build))); const n = kept.reduce((t,p) => t+p[1],0); return n > 0 && kept.reduce((t,p) => t+p[2],0)*10 >= n; });
    const without = records.filter(r => r.kind === 'source').map(r => r.id).filter(id => { const [,b,build] = id.split('-').map(Number); return gone(b,build); });
    for (const row of compare({without}).rows) {
      const list = truth.get(row.id);
      assert.deepEqual([row.before.status === 'supported',row.after.status === 'supported'],[holds(list,false),holds(list,true)]);
      total[row.change] = (total[row.change] ?? 0)+1;
    }
  }
  assert(total.gained > 0 && total.lost > 0);
});
