import test from 'node:test';
import assert from 'node:assert/strict';
import {prepareClaims} from '../src/query.mjs';
import {telemetry,reference,flattened,summary} from '../benchmarks/withdrawal.mjs';

test('shared clock, unequal paths, joint withdrawals and surviving routes',()=>{
  const view=telemetry(128,6,16);
  const compare=prepareClaims(view,1), simple=reference(view), flat=flattened(view);
  for(const n of [0,1,2,5,7,8,9,32,128]){
    const without=Array.from({length:n},(_,i)=>'sensor-'+(i*17%128));
    for(const q of [{without},{without:[...without,'clock']},{without:[...without].reverse()}]) {
      assert.deepEqual(summary(compare(q)),simple(q));
      assert.deepEqual(flat(q),simple(q));
    }
  }
  assert.deepEqual(summary(compare()),simple({without:[]}));
});

test('simple and general evaluators agree under mixed direct and joint support',()=>{
  const view=telemetry(10,4,4);
  view.records.unshift({id:'empty',kind:'claim',known:1,data:{by:'test',text:'empty'}});
  view.records.push({id:'direct',kind:'source',known:1,
    data:{by:'test',text:'independent',supports:'report-1'}});
  const fast=prepareClaims(view,1);
  const general=prepareClaims({...view,records:[...view.records,
    {id:'note',kind:'reading',known:1,refs:['clock'],data:{by:'test',text:'comment'}}]},1);
  const ids=['clock','sensor-1','sensor-5','sensor-9','direct'];
  for(let mask=0;mask<32;mask++){
    const q={without:ids.filter((_,i)=>mask & (1<<i))};
    assert.deepEqual(fast(q),general(q));
  }
  assert.throws(()=>fast({without:['clock','unknown']}));
  assert.deepEqual(fast(),general());
});
