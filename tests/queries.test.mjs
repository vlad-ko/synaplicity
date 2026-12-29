import assert from 'node:assert/strict';
import {test} from 'node:test';
import {spawnSync} from 'node:child_process';
import {parse,format,normalize} from '../src/language.mjs';
import {reader} from '../src/query.mjs';
import {examples,scope} from '../examples/catalog.mjs';

const resolve = scope(examples);
const query = reader(resolve);
const compare = 'IMPACT w1 IN depot ON fast-clock AS OF 45';
const at = ' FROM depot ON fast-clock AS OF 45';
const pick = (result,id) => result.rows.find(row => row.id === id);

test('text and JSON have a single normalized meaning',()=>{
  for (const text of [
    compare,'REVIEW departure IN depot ON main AS OF 30',
    'select *' + at + ';','SELECT id, change' + at + ' WITHOUT w1',
    "select id, BY\nfrom porch on main as of 4 where kind = 'reading';",
    "SELECT *" + at + " WITHOUT w1 WHERE change = 'lost'"
  ]) {
    const request = parse(text);
    assert.deepEqual(parse(format(request)),request);
    assert.deepEqual(query(text),query(JSON.parse(JSON.stringify(request))));
  }
  assert.deepEqual(parse(compare),{dataset:'depot',path:'fast-clock',asOf:45,record:'w1'});
});

test('reject extra statements, malformed selectors and invalid cutoffs',()=>{
  for (const q of [
    'DELETE depot',compare+'; SELECT',compare+' -- comment',compare+';;',
    compare+'6.1',compare.replace('45','-1'),compare.replace('45','045'),
    'SELECT change'+at,'SELECT id, id'+at,'SELECT x'+at,'SELECT *'+at+' WITHOUT',
    'SELECT before'+at,'SELECT state'+at+' WITHOUT w1',
    'SELECT id'+at+' WHERE id = w1',"SELECT *"+at+" WHERE change = 'lost'",
    "SELECT *"+at+" WHERE id = 'w1' OR id = 'v1'",' '.repeat(4097)+compare
  ]) assert.throws(()=>parse(q),SyntaxError,q);
  for (const extra of [{role:'admin'},{asOf:1.2},{asOf:1e9},{asOf:'45'},
    {claim:'w1'},{record:'A'},{record:'x/y'},{select:['id']},{path:null}]) {
    assert.throws(()=>normalize({...parse(compare),...extra}),SyntaxError);
  }
});

test('first pass shows one origin, even when two accounts quote it',()=>{
  const r = query('REVIEW departure IN depot ON main AS OF 30');
  assert.deepEqual(r.rows.filter(x=>x.kind==='source').map(x=>x.id),['w1']);
  assert.deepEqual(pick(r,'b1').refs,['n1']);
  assert.deepEqual(pick(r,'n1').refs,['w1']);
  assert.deepEqual(pick(r,'departure').state.via,['estimate']);
  assert.equal(pick(r,'w1').occurred,-2);
  assert.equal(pick(r,'w1').known,10);
  assert.equal(pick(r,'v1'),undefined);
  assert.equal(pick(query('REVIEW departure IN depot ON main AS OF 9'),'departure').state.status,'unresolved');
});

test('the comparison actually cites both inputs when read alone',()=>{
  const r = query('REVIEW agreement IN depot ON fast-clock AS OF 45');
  assert.deepEqual(r.rows.map(r=>r.id),['w1','v1','h1','adjusted','agreement']);
  assert.deepEqual(pick(r,'agreement').refs,['adjusted','w1']);
  assert.equal(pick(r,'adjusted').state.value,1258);
  assert.equal(pick(r,'agreement').state.value,true);
  const onTime = query('REVIEW agreement IN depot ON on-time AS OF 45');
  assert.equal(pick(onTime,'adjusted').state.value,1262);
  assert.equal(pick(onTime,'agreement').state.status,'unsupported');
});

test('dropping the interview changes only the reasons that need it',()=>{
  const r = query(compare);
  assert.equal(pick(r,'w1').change,'withheld');
  for (const id of ['agreement','estimate','n1','b1']) assert.equal(pick(r,id).change,'lost');
  assert.equal(pick(r,'adjusted').after.value,1258);
  assert.equal(pick(r,'adjusted').change,'unchanged');
  assert.equal(pick(r,'departure').change,'fewer-routes');
  assert.deepEqual(pick(r,'departure').before.via,['estimate','frame']);
  assert.deepEqual(pick(r,'departure').after.via,['frame']);
  assert.equal(pick(r,'match').change,'review');
  assert.equal(pick(r,'identity').after.status,'unresolved');
  const original = query('REVIEW w1 IN depot ON fast-clock AS OF 45');
  assert.equal(original.rows[0].state.status,'supported');
  assert.equal(pick(query(compare.replace('fast-clock','on-time')),'departure').change,'lost');
});

test('removing the clock premise leaves the witness intact',()=>{
  const r = query(compare.replace('w1','h1'));
  assert.equal(pick(r,'agreement').change,'lost');
  assert.equal(pick(r,'adjusted').change,'lost');
  assert.deepEqual(pick(r,'departure').after.via,['estimate']);
  assert.equal(pick(query(compare.replace('w1','n1')),'departure').change,'unchanged');
});

test('knowledge dates and branch boundaries apply before projection',()=>{
  assert.throws(()=>query(compare.replace('45','44')),/Unavailable/);
  assert.throws(()=>query('IMPACT v1 IN depot ON main AS OF 44'),/Unavailable/);
  assert.equal(pick(query('SELECT * FROM depot ON main AS OF 45'),'h1'),undefined);
  assert.ok(pick(query('SELECT * FROM depot ON main AS OF 90'),'check'));
  assert.equal(pick(query('SELECT *'+at.replace('45','90')),'check'),undefined);
  assert.equal(pick(query('SELECT * FROM porch ON main AS OF 3'),'custom'),undefined);
});

test('context and premise are distinct and readings always need a reader',()=>{
  const r = query('IMPACT timer IN porch ON main AS OF 5');
  assert.equal(pick(r,'tea').change,'unchanged');
  assert.equal(pick(r,'qualification').change,'review');
  assert.equal(pick(r,'awake').after.status,'needs-review');
  const plan = query('IMPACT demand IN booking ON main AS OF 19');
  assert.equal(pick(plan,'vendor').change,'unchanged');
  assert.equal(pick(plan,'vendor').after.status,'supported');
});

test('a conjunction can fail without affecting the earlier closure',()=>{
  const text = 'SELECT id FROM booking ON main AS OF 19 WITHOUT staff';
  assert.deepEqual(query(text+" WHERE change = 'lost'").rows,
    [{id:'vendor'},{id:'friday'},{id:'closures'}]);
  assert.equal(pick(query('IMPACT staff IN booking ON main AS OF 19'),'monday').change,'unchanged');
  assert.deepEqual(query(text+" WHERE id = 'missing'").rows,[]);
});

test('out-of-scope records and their dependent text do not reach the reply',()=>{
  const scoped = reader(scope(['depot/fast-clock'],(_,id)=>id!=='w1'));
  for (const q of [compare,compare.replace('w1','nothing'),compare.replace('w1','b1'),
    'REVIEW agreement IN depot ON fast-clock AS OF 45','SELECT * FROM depot ON main AS OF 45']) {
    assert.throws(()=>scoped(q),/^Error: Unavailable in this view$/);
  }
  const text = JSON.stringify(scoped('SELECT *'+at));
  assert.doesNotMatch(text,/w1|n1|b1|estimate|agreement|interview|witness|match/i);
  const visible = scoped('REVIEW departure IN depot ON fast-clock AS OF 45');
  assert.deepEqual(pick(visible,'departure').state.via,['frame']);
});

test('unknown rules cannot generate support',()=>{
  const noRules = reader((...args)=>({...resolve(...args),rules:new Map()}));
  assert.equal(pick(noRules(compare),'adjusted').before.status,'needs-review');
  assert.equal(pick(noRules(compare),'departure').after.status,'needs-review');
});

test('reverse index and fresh full evaluation agree at every visible cutoff',()=>{
  const all = reader(resolve,{fullScan:true});
  let checked = 0;
  for (const key of examples) {
    const [dataset,path] = key.split('/');
    const {records,start} = resolve(dataset,path);
    const cuts = new Set([start,...records.map(row=>row.known).filter(t=>t>=start)]);
    for (const asOf of cuts) {
      const view = query({dataset,path,asOf,select:['id']});
      for (const {id:record} of view.rows) {
        const op = {dataset,path,asOf,record};
        assert.deepEqual(query(op),all(op));
        checked++;
      }
    }
  }
  assert.ok(checked>100);
});

test('an output edit does not affect a later query',()=>{
  const r = query(compare);
  pick(r,'departure').after.via.splice(0);
  pick(r,'b1').refs.push('invented');
  assert.deepEqual(pick(query(compare),'departure').after.via,['frame']);
  assert.deepEqual(pick(query(compare),'b1').refs,['n1']);
});

test('CLI JSON and text agree, errors exit nonzero',()=>{
  const run = arg => spawnSync(process.execPath,['query.mjs',arg],{encoding:'utf8'});
  const a = run(compare), b = run(JSON.stringify(parse(compare)));
  assert.equal(a.status,0);
  assert.equal(a.stdout,b.stdout);
  assert.deepEqual(JSON.parse(a.stdout),query(compare));
  const bad = run(compare+' DELETE');
  assert.ok(bad.status);
  assert.equal(bad.stdout,'');
  assert.ok(JSON.parse(bad.stderr).error);
});

test('setting aside the only reading changes the claim without disproving it',()=>{
  const report = query('IMPACT presence IN porch ON main AS OF 5');
  const claim = pick(report,'awake');
  assert.equal(claim.before.status,'needs-review');
  assert.equal(claim.after.status,'unsupported');
  assert.equal(claim.change,'review');
  assert.equal(pick(report,'tea').change,'unchanged');
  assert.equal(pick(report,'presence').change,'withheld');
  assert.equal(pick(report,'qualification').change,'unchanged');
});

test('a compact comparison includes the premise and every affected result',()=>{
  const statement = "SELECT id, change FROM booking ON main AS OF 19 WITHOUT book WHERE change <> 'unchanged'";
  const request = parse(statement.replace(" <> ","<>"));
  assert.deepEqual(request.where,{field:'change',value:'unchanged',negate:true});
  assert.equal(format(request),statement);
  assert.deepEqual(query(request),query(statement));
  assert.deepEqual(query(request).rows,[
    {id:'vendor',change:'lost'}, {id:'book',change:'withheld'},
    {id:'monday',change:'lost'}, {id:'closures',change:'lost'}
  ]);
  assert.deepEqual(query("SELECT id FROM porch ON main AS OF 5 WITHOUT presence WHERE change <> 'unchanged'").rows,
    [{id:'awake'},{id:'presence'}]);
});

test('inequality respects scope and cutoff, even on a field omitted from the reply',()=>{
  const scoped = reader(scope(['porch/main'],(_,id)=>id!=='light'));
  assert.deepEqual(scoped("SELECT id FROM porch ON main AS OF 3 WHERE kind <> 'claim'").rows,
    [{id:'ask'},{id:'okay'}]);
  const q = "SELECT id FROM porch ON main AS OF 3 WHERE id = 'ask'";
  assert.deepEqual(parse(q).where,{field:'id',value:'ask'});
  for (const op of ['< >','!=','<','>','<>=']) assert.throws(()=>parse(q.replace('=',op)),SyntaxError);
  for (const negate of [false,null,1,'true']) {
    const req = parse(q);
    assert.throws(()=>normalize({...req,where:{...req.where,negate}}),SyntaxError);
  }
});
