import assert from 'node:assert/strict';
import {performance} from 'node:perf_hooks';
import {prepareMinimum} from '../src/minimum.mjs';

function exercise(count,shared) {
  const records=[];
  function add(kind,id,refs=[],supports) {
    records.push({kind,id,refs,known:1,data:{by:'fixture',text:id,supports}});
  }
  add('claim','report');
  if (shared) add('source','clock');
  for (let i=0;i<count;i++) {
    add('source','s'+i);
    if (!shared) add('source','t'+i);
    add('derived','r'+i,['s'+i,shared?'clock':'t'+i],'report');
  }
  const start=performance.now();
  const find=prepareMinimum({start:1,revision:'v1',records,rules:new Map(),allow:()=>true},1);
  const prepared=performance.now();
  const answer=find({claim:'report'});
  const end=performance.now();
  if (shared) assert.deepEqual(answer.sets,[['clock']]);
  else if (count===10) {
    assert.equal(answer.size,10);
    assert.equal(answer.sets.length,1024);
  } else {
    assert.equal(answer.status,'budget');
    assert.equal(answer.sets.length,0);
  }
  console.log({count,shared,prepareMs:prepared-start,firstSearchMs:end-prepared,
    states:answer.states,status:answer.status,ties:answer.sets.length});
}
exercise(1000,true);
exercise(10,false);
exercise(12,false);
