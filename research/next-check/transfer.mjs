import assert from 'node:assert/strict';
import {choose} from './choose.mjs';
for(const [first,second] of [['June 12','June 19'],['v1','v2']]){
 const rows=[first,second].flatMap(a=>[first,second].map(b=>({
   weight:1,answer:a===b,values:[a===second||b===second,a===second,b===second]
 })));
 for(const budget of [1,2]){
   const {plan}=choose(rows,[1,1,1],budget);
   const resolved=rows.filter(row=>{
     let possible=rows, p=plan;
     while(p.i!==undefined){
       const v=row.values[p.i];
       possible=possible.filter(r=>r.values[p.i]===v);
       p=v?p.yes:p.no;
     }
     return possible.every(x=>x.answer===row.answer);
   });
   assert.equal(resolved.length,budget===1?1:4);
 }
}
