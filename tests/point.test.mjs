import test from 'node:test';
import assert from 'node:assert/strict';
import {history,restore} from '../src/history.mjs';
import {openHistory} from '../src/sqlite.mjs';

const source=(id,text)=>({id,kind:'source',known:1,data:{by:'fixture',text}});
test('point reads respect historical boundaries, sibling reuse and late reports',()=>{
  const db=openHistory(':memory:','incident','step');
  try {
    const expected=[];
    function add(path,parent,...records){
      const pin=db.append({path,parent,records});
      expected[pin]=[...(expected[parent]??[]),...records];
      return pin;
    }
    const r=add('main',null,source('base','first'),source('log','initial'));
    const a=add('a',r,source('clock','disputed'));
    const b=add('b',r,source('clock','confirmed'));
    const late=add('main',r,source('clock','correction'));
    const next=add('a',a,source('extra','later'));
    const child=add('nested',a,{id:'derived',kind:'derived',known:2,refs:['clock'],data:{by:'test',text:'depends'}});
    const store=db.load();
    for(const h of [store,restore(store.toJSON())]){
      for(const pin of [late,child,b,next,r,a]){
        for(const id of ['base','log','clock','derived','extra','missing']){
          const row=h.get(pin,id);
          assert.deepEqual(row,expected[pin].find(x=>x.id===id)??null);
          if(row){row.data.text='edited';row.refs?.pop();}
          assert.deepEqual(h.get(pin,id),expected[pin].find(x=>x.id===id)??null);
        }
      }
      assert.throws(()=>h.get(999,'base'),/revision/);
      assert.throws(()=>h.get(r,null),/ID/);
    }
  } finally {db.close();}
});
