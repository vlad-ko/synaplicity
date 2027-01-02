import {prepareClaims} from '../../src/query.mjs';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';

const cases=JSON.parse(readFileSync(new URL('./cases.json',import.meta.url)));
function subsets(items){
  return items.reduce((sets,x)=>sets.concat(sets.map(s=>s.concat(x))),[[]]);
}
function study([title,worlds,raw,label,expected]){
  const reports=raw.map(([text,deps,allowed])=>({text,refs:deps.split(' '),allowed:allowed.split(' ')}));
  const sources=[...new Set(reports.flatMap(r=>r.refs))].sort();
  const records=[];
  function add(id,kind,text,refs=[],supports){
    records.push({id,kind,known:1,refs,data:{text,by:title,supports}});
  }
  for(const id of sources)add(id,'source',id);
  for(const [i,w] of worlds.entries()){
    add('exclude-'+i,'claim','Exclude '+w);
    for(const [j,r] of reports.entries())
      if(!r.allowed.includes(w))add('via-'+i+'-'+j,'derived',r.text,r.refs,'exclude-'+i);
  }
  const compare=prepareClaims({revision:'r9',unit:'step',start:1,mode:'record',records,rules:new Map(),allow:()=>true},1);
  const engine=without=>compare({without}).rows.flatMap((r,i)=>r.after.status==='supported'?[]:[worlds[i]]);
  const active=without=>reports.filter(r=>!r.refs.some(x=>without.includes(x)));
  const scan=without=>active(without).reduce((left,r)=>left.filter(w=>r.allowed.includes(w)),worlds);
  function fixes(without,fn){
    if(fn(without).length)return [];
    const good=subsets(sources.filter(s=>!without.includes(s))).filter(s=>fn(without.concat(s)).length);
    const k=Math.min(...good.map(s=>s.length));
    return good.filter(s=>s.length===k).map(s=>s.join('+')).sort();
  }
  let states=0,changes=0;
  for(const off of subsets(sources)){
    const prev=engine(off);
    assert.deepEqual(prev,scan(off));
    assert.deepEqual(fixes(off,engine),fixes(off,scan));
    states++;
    for(const id of sources.filter(x=>!off.includes(x))){
      const next=off.concat(id);
      assert.deepEqual(engine(next),scan(next));
      assert.deepEqual(engine(off),prev);
      changes++;
    }
  }
  const pairwise=reports.some(a=>reports.some(b=>!a.allowed.some(w=>b.allowed.includes(w))))?'conflict':'compatible';
  const possible=engine([]), verdict=possible.length?'compatible':'conflict', minimum=fixes([],engine);
  return {title,states,changes,label,pairwise,verdict,possible,minimum,match:label===verdict&&JSON.stringify(expected)===JSON.stringify(minimum)};
}
const results=cases.map(study);
console.log(JSON.stringify(results,null,2));
assert.ok(results.slice(0,-1).every(r=>r.match));
assert.equal(results.at(-1).match,false);
