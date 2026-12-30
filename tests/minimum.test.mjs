import test from 'node:test';
import assert from 'node:assert/strict';
import {prepareMinimum} from '../src/minimum.mjs';
import {view,people,sources,investigate} from '../examples/platform/case.mjs';
const minimum=prepareMinimum(view,1);
const ids=sources.map(([id])=>id);
const subsets=Array.from({length:128},(_,i)=>ids.filter((_,j)=>i&(1<<j)));
const keys=sets=>sets.map(set=>[...set].sort().join(',')).sort();

test('all five claims under every starting subset agree with enumeration',()=>{
  const results=subsets.map(set=>investigate(set).alibis);
  let checks=0;
  for (const [mask,without] of subsets.entries()) for(const [i,name] of people.entries()) {
    const answer=minimum({claim:name.toLowerCase(),without});
    const wins=subsets.filter((_,extra)=>!(mask&extra)&&!results[mask|extra][i].supported);
    const size=Math.min(...wins.map(set=>set.length));
    assert.equal(answer.size,size);
    assert.equal(answer.status,size?'minimum':'already-open');
    assert.deepEqual(keys(answer.sets),size?keys(wins.filter(set=>set.length===size)):[]);
    checks++;
  }
  assert.equal(checks,640);
});

test('tied answers, fixed sources, bounded search and immutable route data',()=>{
  assert.deepEqual(keys(minimum({claim:'dee'}).sets),['cafe,call','call,clock']);
  assert.deepEqual(keys(minimum({claim:'ada',fixed:['clock']}).sets),['gate,lift']);
  assert.equal(minimum({claim:'dee',fixed:['call']}).status,'protected');
  assert.throws(()=>minimum({claim:'ada',fixed:['gate'],without:['gate']}));
  const stopped=minimum({claim:'dee',maxStates:3});
  assert.equal(stopped.status,'budget');
  assert.deepEqual(stopped.sets,[]);
  assert.throws(()=>minimum({claim:'ada'}).routes[0].sources.pop());
});

test('permissions and cutoff precede search, unsupported semantics fail explicitly',()=>{
  const records=view.records.map(r=>r.id==='call'?{...r,known:2}:r);
  for (const find of [prepareMinimum({...view,records},1),prepareMinimum({...view,allow:id=>id!=='call'},1)]) {
    assert.deepEqual(keys(find({claim:'dee'}).sets),['cafe','clock']);
    assert.throws(()=>find({claim:'dee',without:['call']}),/Unavailable/);
    assert.throws(()=>find({claim:'unknown'}),/Unavailable/);
  }
  const reading={kind:'reading',id:'opinion',known:1,refs:['gate'],data:{by:'R',text:'?',supports:'eli'}};
  assert.throws(()=>prepareMinimum({...view,records:[...records,reading]},1)({claim:'eli'}),/positive/);
});

test('overlapping paths deduplicate a shared ancestor and equal solutions',()=>{
  const records=[
    {id:'q',kind:'claim'},...['a','b','c'].map(id=>({id,kind:'source'})),
    {id:'pair',kind:'derived',refs:['a','b']},
    ...[['pair','a'],['b','c'],['c','a']].map((refs,i)=>({id:'r'+i,kind:'derived',refs,supports:'q'}))
  ].map(r=>({...r,known:1,data:{by:'fixture',text:r.id,supports:r.supports}}));
  const answer=prepareMinimum({...view,records},1)({claim:'q'});
  assert.deepEqual(keys(answer.sets),['a,b','a,c','b,c']);
});
