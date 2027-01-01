import assert from 'node:assert/strict';
import {choose} from './choose.mjs';
const print=x=>console.log(JSON.stringify(x));
const sum=ws=>ws.reduce((s,w)=>s+w.weight,0);
const done=ws=>ws.every(w=>w.answer===ws[0].answer);
function replay(ws,plan,costs,b){
  if(plan.i===undefined) return done(ws)?sum(ws):0;
  const i=plan.i;
  assert(costs[i]<=b);
  return replay(ws.filter(w=>!w.values[i]),plan.no,costs,b-costs[i])+
         replay(ws.filter(w=>w.values[i]),plan.yes,costs,b-costs[i]);
}
function fixed(ws,costs,b){
  let best=0;
  function extend(groups,start,left){
    best=Math.max(best,groups.reduce((s,g)=>s+(done(g)?sum(g):0),0));
    if(!left)return;
    for(let i=start;i<costs.length;i++) if(costs[i]<=left)
      extend(groups.flatMap(g=>[g.filter(w=>w.values[i]),g.filter(w=>!w.values[i])]).filter(g=>g.length),i+1,left-costs[i]);
  }
  extend([ws],0,b);
  return best;
}
function brute(ws,n){
  let best=0;
  for(let i=0;i<n;i++)for(let j=0;j<n;j++)for(let k=0;k<n;k++){
    const leaves=[[],[],[],[]];
    for(const w of ws)leaves[2*Number(w.values[i])+Number(w.values[w.values[i]?j:k])].push(w);
    best=Math.max(best,leaves.reduce((s,g)=>s+(done(g)?sum(g):0),0));
  }
  return best;
}
function measure(fn){const start=performance.now(), result=fn(); return [result,performance.now()-start]}
function run(ws,costs,b){
  const scores=[],ms=[];
  for(const greedy of [true,false]){
    const [{plan},time]=measure(()=>choose(ws,costs,b,greedy));
    assert.equal(replay(ws,plan,costs,b),plan.score);
    scores.push(plan.score); ms.push(time);
  }
  const [score,time]=measure(()=>fixed(ws,costs,b));
  assert(scores[1]>=Math.max(scores[0],score));
  return {total:sum(ws),greedy:scores[0],adaptive:scores[1],fixed:score,ms:[...ms,time]};
}
const four=[0,1,2,3].map(i=>({weight:1,answer:i===0||i===3,values:[!!i,!!(i&2),!!(i&1)]}));
for(const b of [1,2]) print({trial:'friday',b,...run(four,[1,1,1],b),first:choose(four,[1,1,1],b).plan.i});
let count=0;
for(let t=1;t<15;t++)for(let a=0;a<16;a++)for(let b=0;b<16;b++){
  const ws=four.map((w,i)=>({weight:1,answer:!!(t>>i&1),values:[a,b,12].map(v=>!!(v>>i&1))}));
  assert.equal(choose(ws,[1,1,1],2).plan.score,brute(ws,3)); count++;
}
print({trial:'oracle',count});
function generate(seed){
  const rand=n=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)>>>8)%n;
  return (n,unit=false)=>{
    const ws=Array.from({length:16},()=>({weight:1+rand(5),answer:!!rand(2),
      values:Array.from({length:n},()=>!!rand(2))}));
    return [ws,Array.from({length:n},()=>unit?1:1+rand(2))];
  };
}
const seeds=process.argv.slice(2).map(Number);
assert.equal(seeds.length,3);
for(const seed of seeds){
  const gen=generate(seed);
  for(let i=0;i<100;i++)print({trial:'mix',seed,i,...run(...gen(8),3)});
}
for(const n of [10,100,1000]){
  const [ws,costs]=generate(seeds[0])(n,true);
  const [result,ms]=measure(()=>choose(ws,costs,2));
  assert.equal(replay(ws,result.plan,costs,2),result.plan.score);
  if(n<=100)assert.equal(brute(ws,n),result.plan.score);
  print({trial:'width',n,ms,splits:result.splits,score:result.plan.score,total:sum(ws)});
}
