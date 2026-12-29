import {test} from 'node:test';
import assert from 'node:assert/strict';
import {reader} from '../src/query.mjs';
import {parse,normalize,format} from '../src/language.mjs';
import {examples,scope} from '../examples/catalog.mjs';

const read = reader(scope(examples));
const command = 'FIRST SUPPORT FOR departure IN depot ON main AS OF 90';

test('first support is a read-only operation with one JSON equivalent',()=>{
  const q = {dataset:'depot',path:'main',asOf:90,firstSupport:'departure'};
  assert.deepEqual(parse(command.toLowerCase()+';'),q);
  assert.equal(format(q),command);
  assert.deepEqual(read(q),read(command));
  for(const extra of [{since:10},{claim:'departure'},{without:''},{without:null},{firstSupport:'?'},{role:'ops'}])
    assert.throws(()=>normalize({...q,...extra}),SyntaxError);
  for(const s of [command.replace('FOR ',''),command+' WITHOUT',command+' WITHOUT w1 WITHOUT n1',command+'; SELECT *'])
    assert.throws(()=>parse(s),SyntaxError);
});

test('the first proof excludes later evidence and context, including repeated accounts',()=>{
  const report = read(command);
  assert.equal(report.firstAt,10);
  assert.deepEqual(report.rows.map(r=>r.id),['departure','w1','estimate']);
  assert.deepEqual(report.rows,read(command.replace('90','10')).rows);
  assert.doesNotMatch(JSON.stringify(report.rows),/"n1"|"b1"|"check"|"v1"|"match"|"identity"|camera/i);
  assert.equal(read('FIRST SUPPORT FOR monday IN booking ON main AS OF 19').firstAt,9);
  assert.equal(read('FIRST SUPPORT FOR vendor IN booking ON main AS OF 19').firstAt,19);
  assert.equal(read('FIRST SUPPORT FOR custom IN porch ON main AS OF 5').firstAt,4);
  for (const s of [command.replace('90','9'),'FIRST SUPPORT FOR awake IN porch ON main AS OF 5',
    'FIRST SUPPORT FOR agreement IN depot ON on-time AS OF 45']) {
    assert.equal(read(s).firstAt,null);
    assert.deepEqual(read(s).rows,[]);
  }
});

test('a fork starts at its own boundary and includes all tied routes in scope',()=>{
  const s = 'FIRST SUPPORT FOR departure IN depot ON fast-clock AS OF 90';
  const report = read(s);
  assert.equal(report.firstAt,45);
  assert.equal(report.mode,'hypothetical');
  assert.equal(report.rows.find(r=>r.id==='adjusted').state.value,1258);
  assert.deepEqual(report.rows[0].refs,['estimate','frame']);
  let calls=0;
  const allowed = scope(['depot/fast-clock'],(_,id)=>id!=='w1');
  const restricted = reader((...args)=>{calls++;return allowed(...args);});
  const filtered = restricted(s);
  assert.equal(calls,1);
  assert.deepEqual(filtered.rows[0].refs,['frame']);
  assert.doesNotMatch(JSON.stringify(filtered),/w1|estimate|interview/i);
  for(const key of ['nothing','w1','estimate'])
    assert.throws(()=>restricted(s.replace('departure',key)),/Unavailable in this view/);
  assert.throws(()=>read(s.replace('90','44')),/Unavailable in this view/);
});

test('a zero cutoff is valid and a later route cannot appear in the first proof',()=>{
  const records=[
    {id:'q',kind:'claim',known:0,data:{by:'a',text:'Door open'}},
    ...[0,0,5].map((known,i)=>({id:'s'+i,kind:'source',known,data:{by:'b',text:'Door',supports:'q'}}))
  ];
  const view={revision:'v1',mode:'record',start:0,unit:'hour',allow:()=>true,records,rules:new Map()};
  const r=reader(()=>view)('FIRST SUPPORT FOR q IN gate ON main AS OF 5');
  assert.equal(r.firstAt,0);
  assert.deepEqual(r.rows[0].state.via,['s0','s1']);
  assert.deepEqual(r.rows[0].refs,['s0','s1']);
  assert.equal(r.rows.length,3);
  const bad = {...view,records:[records[0],records[3],records[2]]};
  assert.throws(()=>reader(()=>bad)('FIRST SUPPORT FOR q IN gate ON main AS OF 5'),/Invalid host snapshot/);
});

test('a first support time agrees with independent point queries on all fixtures',()=>{
  for (const key of examples) {
    const [dataset,path]=key.split('/');
    const {start,records}=scope(examples)(dataset,path);
    const ticks = [...new Set([start,...records.map(r=>r.known).filter(n=>n>start)])];
    const seen=new Map();
    for (const asOf of ticks) {
      const request={dataset,path,asOf};
      for (const {id,state} of read({...request,select:['id','state']}).rows) {
        if(state.status==='supported' && !seen.has(id)) seen.set(id,asOf);
        const result=read({...request,firstSupport:id});
        assert.equal(result.firstAt,seen.get(id)??null,key+' '+id);
        const proof=new Set(result.rows.map(r=>r.id));
        for (const row of result.rows) {
          assert.ok(row.known<=result.firstAt);
          assert.equal(row.state.status,'supported');
          assert.deepEqual(row.refs,row.state.via);
          assert.ok(row.refs.every(ref=>proof.has(ref)));
        }
      }
    }
  }
});

test('without the probe only a later disclosure supports the incident',()=>{
  const sql='FIRST SUPPORT FOR timeouts IN incident ON main AS OF 7 WITHOUT probe';
  const q={dataset:'incident',path:'main',asOf:7,firstSupport:'timeouts',without:'probe'};
  assert.deepEqual(parse(sql),q);
  assert.equal(format(q),sql);
  const r=read(q);
  assert.deepEqual(read(sql),r);
  assert.equal(r.firstAt,7);
  assert.deepEqual(r.rows.map(row=>row.id),['timeouts','trace']);
  assert.equal(r.rows[1].occurred,3);
  assert.deepEqual(r.rows[0].refs,['trace']);
  assert.deepEqual(r.rows[0].context,[]);
  assert.equal(read({...q,asOf:5}).firstAt,null);
  assert.equal(read({...q,without:'page'}).firstAt,1);
  assert.equal(read({...q,without:'trace'}).firstAt,1);
  assert.equal(read({...q,without:'timeouts'}).firstAt,null);
  assert.equal(read(sql.split(' WITHOUT')[0]).firstAt,1);
});

test('check visibility even for omissions outside the proof',()=>{
  const limited=reader(scope(['incident/main'],(_,id)=>id!=='rollback'));
  for(const key of ['missing','rollback','trace'])
    assert.throws(()=>limited('FIRST SUPPORT FOR timeouts IN incident ON main AS OF 5 WITHOUT '+key),
      /^Error: Unavailable in this view$/);
  const fork=read('FIRST SUPPORT FOR departure IN depot ON fast-clock AS OF 45 WITHOUT w1');
  assert.equal(fork.firstAt,45);
  assert.deepEqual(fork.rows[0].refs,['frame']);
  assert.equal(fork.mode,'hypothetical');
  assert.equal(read('FIRST SUPPORT FOR agreement IN depot ON fast-clock AS OF 45 WITHOUT w1').firstAt,null);
});

test('earliest remaining proof matches point-by-point evaluation for every visible omission',()=>{
  for(const key of examples){
    const [dataset,path]=key.split('/');
    const {records,start}=scope(examples)(dataset,path);
    const ticks=[...new Set([start,...records.map(r=>Math.max(start,r.known))])];
    const seen=new Map();
    for(const asOf of ticks){
      const q={dataset,path,asOf};
      const visible=read({...q,select:['id','state']}).rows;
      for(const {id:without} of visible){
        const impact=read({...q,record:without}).rows;
        for(const {id,after} of impact){
          const pair=without+'/'+id;
          if(after.status==='supported'&&!seen.has(pair)) seen.set(pair,asOf);
          const r=read({...q,firstSupport:id,without});
          assert.equal(r.firstAt,seen.get(pair)??null,key+' '+pair);
          assert.equal(r.rows.length===0,r.firstAt===null);
          for(const row of r.rows){
            assert.notEqual(row.id,without);
            assert.ok(row.known<=r.firstAt);
            assert.deepEqual(row.state.via,row.refs);
            assert.ok(row.refs.every(ref=>r.rows.some(item=>item.id===ref)));
          }
        }
      }
      // Before a later omission becomes visible its absence is the baseline.
      for(const {id:without} of records.filter(r=>r.known>asOf)){
        for(const {id,state} of visible){
          const pair=without+'/'+id;
          if(state.status==='supported'&&!seen.has(pair)) seen.set(pair,asOf);
        }
      }
    }
  }
});
