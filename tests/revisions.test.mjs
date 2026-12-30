import test from 'node:test';
import assert from 'node:assert/strict';
import {history,restore} from '../src/history.mjs';
import {openHistory} from '../src/sqlite.mjs';
const row=(id,known=1,retracts)=>({id,kind:'source',known,data:{by:'desk',text:id,...(retracts?{retracts}:{})}});

test('corrections are local to a pin, time and path, including reversals',()=>{
  const db=openHistory(':memory:','reports','step');
  try {
    const append=(path,parent,...records)=>db.append({path,parent,records});
    const root=append('main',null,row('report'));
    const a=append('main',root,row('notice',2,'report'));
    const b=append('other',root,row('notice',3));
    const c=append('main',a,row('restore',4,'notice'));
    const d=append('other',b,row('withdraw',4,'report'),row('again',4,'report'),row('cancel',4,'again'));
    assert.throws(()=>append('other',d,row('bad',5,'restore')),/earlier source/);
    const loaded=db.load();
    for(const h of [loaded,restore(loaded.toJSON())]){
      assert.deepEqual(h.withdrawals(root,9),[]);
      assert.deepEqual(h.withdrawals(c,1),[]);
      assert.deepEqual(h.withdrawals(c,2),['report']);
      assert.deepEqual(h.withdrawals(c,4),['notice']);
      assert.deepEqual(h.withdrawals(d,4),['again','report']);
      assert.deepEqual(h.withdrawals(b,4),[]);
      const delta=h.diff(c,b);
      assert.equal(delta.common,root);
      assert.deepEqual(delta.left.map(x=>x.revision),[a,c]);
      assert.deepEqual(delta.right.map(x=>x.revision),[b]);
      delta.left[0].records[0].data.text='edited';
      assert.equal(h.get(a,'notice').data.text,'notice');
      assert.deepEqual(h.diff(a,a),{common:a,left:[],right:[]});
      assert.deepEqual(h.diff(root,b).left,[]);
      assert.throws(()=>h.diff(99,99),/revision/);
      assert.throws(()=>h.withdrawals(null,1),/revision/);
    }
  } finally {db.close();}
});

test('prepared reads match independent ancestry including sibling collisions and gaps',()=>{
  const h=history('reports','step'),expected=[[]];
  for(let pin=1;pin<=255;pin++){
    const parent=Math.floor(pin/2)||null;
    const record=row('level'+Math.floor(Math.log2(pin))+'-'+pin%3);
    record.data.text=String(pin);
    h.append({path:'p'+pin,parent,records:[record]});
    expected.push([...(expected[parent??0]),record]);
  }
  const get=h.prepareGet();
  for(let pin=1;pin<=255;pin++) for(let i=0;i<24;i++){
    const id='level'+Math.floor(i/3)+'-'+i%3;
    assert.deepEqual(get(pin,id),expected[pin].find(r=>r.id===id)??null);
  }
  get(1,'level0-1').data.text='changed';
  assert.equal(get(255,'level0-1').data.text,'1');
  const next=h.append({path:'p1',parent:1,records:[row('late')]});
  assert.throws(()=>get(next,'late'),/prepared revision/);
  assert.equal(get(1,'late'),null);
  assert.equal(h.prepareGet()(next,'late').id,'late');
});
