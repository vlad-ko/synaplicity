import {test} from 'node:test';
import assert from 'node:assert/strict';
import {parse,format,normalize} from '../src/language.mjs';
import {reader} from '../src/query.mjs';
import {examples,scope} from '../examples/catalog.mjs';

const run = reader(scope(examples));
const request = 'CHANGES IN booking ON main BETWEEN 2 AND 19';
const interval = {dataset:'booking',path:'main',since:2,asOf:19};

test('the time window has one text and JSON meaning',()=>{
  assert.deepEqual(parse(request.toLowerCase()+';'),interval);
  assert.equal(format(interval),request);
  assert.deepEqual(run(request),run(interval));
  const results = run(interval).rows;
  assert.deepEqual(results.filter(r=>r.kind==='derived').map(r=>[r.id,r.at]),
    [['monday',9],['friday',19],['closures',19]]);
  assert.ok(results.every(r=>r.at>2 && r.at<=19));
  assert.deepEqual(run({...interval,since:19}).rows,[]);
  for (const suffix of ['02 AND 19','-1 AND 2','19 AND 18','1 AND 1.5','1 TO 5',
    '2 AND 19 WITHOUT staff','2 AND 19; SELECT','1 AND 1000000000'])
    assert.throws(()=>parse(request.replace('2 AND 19',suffix)),SyntaxError);
  for (const extra of [{since:-1},{since:null},{since:1.2},{since:20},{since:'2'},
    {record:'staff'},{select:['id']},{role:'admin'}])
    assert.throws(()=>normalize({...interval,...extra}),SyntaxError);
});

test('a late disclosure changes an earlier claim only when it arrives',()=>{
  const events = run('CHANGES IN depot ON main BETWEEN 0 AND 45').rows;
  const updates = events.filter(r=>r.id==='departure');
  assert.deepEqual(updates.map(r=>r.at),[10,17,24,45]);
  assert.equal(updates[0].before.state.status,'unresolved');
  assert.deepEqual(updates[0].after.state.via,['estimate']);
  assert.deepEqual(updates[0].after.context,[]);
  assert.deepEqual(updates[1].after.context,['n1']);
  assert.deepEqual(updates[2].before,updates[1].after);
  assert.equal(events.find(r=>r.id==='v1').occurred,2);
  assert.equal(events.find(r=>r.id==='v1').at,45);
  assert.deepEqual(run('CHANGES IN depot ON main BETWEEN 0 AND 24').rows,
    events.filter(e=>e.at<=24));
  assert.equal(events.filter(e=>e.id==='departure' && e.at===45).length,1);
});

test('one revision and visibility scope apply to the entire window',()=>{
  let calls = 0;
  const resolve = scope(['depot/main'],(_,id)=>id!=='w1');
  const limited = reader((...args)=>{calls++;return resolve(...args);});
  const result = limited('CHANGES IN depot ON main BETWEEN 0 AND 90');
  assert.equal(calls,1);
  assert.doesNotMatch(JSON.stringify(result),/w1|estimate|n1|b1|interview|witness|identity|match/i);
  assert.throws(()=>limited('CHANGES IN porch ON main BETWEEN 1 AND 4'),/Unavailable/);
  assert.throws(()=>run('CHANGES IN depot ON fast-clock BETWEEN 44 AND 45'),/Unavailable/);
  assert.deepEqual(run('CHANGES IN depot ON fast-clock BETWEEN 45 AND 90').rows,[]);
});

test('equal timestamps are atomic and gaps do not repeat rule evaluation',()=>{
  const records=[
    {id:'q',kind:'claim',known:1,data:{by:'a',text:'Question'}},
    {id:'s',kind:'source',known:1,data:{by:'b',text:'Report',supports:'q'}},
    {id:'d',kind:'derived',known:1,refs:['s'],data:{by:'c',text:'Copy',rule:'copy',about:'q'}},
    {id:'e',kind:'source',known:999999999,data:{by:'b',text:'More',supports:'q'}}
  ];
  let count=0;
  const view={revision:'v1',mode:'record',start:0,unit:'day',allow:()=>true,records,
    rules:new Map([['copy',()=>{count++;return true;}]])};
  const read=reader(()=>view);
  const q=read('CHANGES IN log ON main BETWEEN 0 AND 999999999').rows.filter(e=>e.id==='q');
  assert.equal(count,1);
  assert.equal(q.length,2);
  assert.equal(q[0].before,null);
  assert.deepEqual(q[0].after.context,['d']);
  assert.deepEqual(q[0].after.state.via,['s']);
  assert.deepEqual(q[1].after.state.via,['s','e']);
  assert.deepEqual(q[1].before,q[0].after);
  assert.throws(()=>reader(()=>({...view,records:[records[0],records[3],records[1],records[2]]}))
    ('CHANGES IN log ON main BETWEEN 0 AND 999999999'),
    /Invalid host snapshot/);
});

// Cross-check every event against independent point queries, including context-only updates.
test('events match the differences between consecutive REVIEW snapshots',()=>{
  for(const key of examples) {
    const [dataset,path]=key.split('/');
    const {records,start}=scope(examples)(dataset,path);
    const ticks=[...new Set([start,...records.map(r=>r.known).filter(t=>t>start)])];
    const read = asOf=>run({dataset,path,asOf,select:['id']}).rows.map(({id})=>{
      const {state,refs,context}=run({dataset,path,asOf,claim:id}).rows.find(r=>r.id===id);
      return [id,{state,refs,context}];
    });
    const expected=[];
    let prior = new Map(read(start));
    for (const at of ticks.slice(1)) {
      const next = new Map(read(at));
      for (const [id,after] of next) {
        const before=prior.get(id)??null;
        if(JSON.stringify(before)!==JSON.stringify(after)) expected.push({id,at,before,after});
      }
      prior=next;
    }
    const actual=run({dataset,path,since:start,asOf:ticks.at(-1)}).rows;
    const order=(a,b)=>a.at-b.at||a.id.localeCompare(b.id);
    assert.deepEqual(actual.map(({id,at,before,after})=>({id,at,before,after})).sort(order),
      expected.sort(order),key);
  }
});
