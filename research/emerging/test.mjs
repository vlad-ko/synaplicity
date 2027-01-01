// Random rule networks, random corrections, overlaps, restorations and late evidence. After every step the index must equal a plain recomputation.
import assert from 'node:assert/strict'; import {Watch} from './watch.mjs';
function random(seed) {let x=seed*2654435761>>>0||1; return n=>{x^=x<<13;x>>>=0;x^=x>>>17;x^=x<<5;x>>>=0;return x%n;};}
function plain(nodes,cover) {const on=[]; nodes.forEach((x,i)=>{if(x.input) on[i]=!cover[i];}); nodes.forEach((x,i)=>{ // written separately from the index, straight from the rule descriptions
  if(x.input) return; const live=x.of.filter(j=>on[j]); let h=0,n=0; for(const j of live) if(nodes[j].input) {h+=nodes[j].hit;n+=nodes[j].n;}
  on[i]={share:()=>n>0&&h/n>=x.min?.[0]/x.min?.[1]-1e-12,atLeast:()=>live.length>=x.k,any:()=>live.length>=1,all:()=>live.length===x.of.length,none:()=>live.length===0,only:()=>live.length===1,test:()=>x.test(live)}[x.rule]();}); return on;}
let steps=0,gained=0,lost=0,chain=0; const byRule={};
for(let seed=1;seed<=400;seed++) {
  const r=random(seed), nodes=[], I=6+r(20); for(let i=0;i<I;i++) {const n=1+r(40); nodes.push({input:true,n,hit:r(4)?0:r(n+1)});}
  const pick=(k,top)=>[...new Set(Array.from({length:k},()=>r(top)))].sort((a,b)=>a-b);
  for(let k=0;k<12+r(20);k++) {const rule=['share','atLeast','any','all','none','only','test'][r(7)], of=pick(1+r(6),rule==='share'?I:nodes.length), x={rule,of}; if(rule==='share') x.min=[1+r(3),10]; if(rule==='atLeast') x.k=1+r(3);
    if(rule==='test') x.test=live=>live.length>0&&Math.max(...live)%2===0; // "the newest surviving item says yes". Cannot be undone by counting
    nodes.push(x);}
  const w=new Watch(nodes), cover=nodes.map(()=>0), open=[]; assert.deepEqual([...w.on.subarray(0,w.nodes.length)].map(Boolean),plain(nodes,cover));
  for(let s=0;s<25;s++) {
    const before=[...w.on.subarray(0,w.nodes.length)], full=w.nodes.map((x,i)=>x.input?null:w.routes(i).join()); let report;
    const a=r(10); if(a<5||!open.length) {const set=w.nodes.map((x,i)=>i).filter(i=>w.nodes[i].input&&r(4)===0); open.push(set); set.forEach(i=>cover[i]++); report=w.move(set,1);}
    else if(a<8) {const set=open.splice(r(open.length),1)[0]; set.forEach(i=>cover[i]--); report=w.move(set,-1);}
    else {const shares=w.nodes.map((x,i)=>i).filter(i=>['share','any','none','only','atLeast'].includes(w.nodes[i].rule)); if(!shares.length) continue; const c=r(3)===0?1:0; cover.push(c); before.push(0); full.push(null); if(c) open.push([w.nodes.length]); report=w.arrive([{node:{input:true,n:1+r(30),hit:1},feeds:[shares[r(shares.length)]],covered:c}]);}
    const want=plain(w.nodes,cover); assert.deepEqual([...w.on.subarray(0,w.nodes.length)].map(Boolean),want,`seed ${seed} step ${s}`);
    const said=new Set(); for(let k=0;k<report.length;k+=2) {const i=report[k]; said.add(i); assert.equal(report[k+1],before[i]); if(before[i]!==w.on[i]) {w.on[i]?gained++:lost++; byRule[w.nodes[i].rule]??=[0,0]; byRule[w.nodes[i].rule][w.on[i]?0:1]++; if(w.rank[i]>1) chain++;}}
    w.nodes.forEach((x,i)=>{if(!x.input&&(before[i]!==w.on[i]||full[i]!==w.routes(i).join())) assert(said.has(i),'a change was not reported');}); steps++;
  }
}
assert.throws(()=>new Watch([{input:true},{rule:'none',of:[2]},{rule:'none',of:[1]}]),/Circular/);
// Removal alone, from a fresh start: which rules can switch on?
const on={}; for(let seed=1;seed<=400;seed++) {const r=random(seed+9000), of=[0,1,2,3], inp=of.map(()=>{const n=1+r(20);return {input:true,n,hit:r(3)?0:r(n+1)};}); for(const x of [{rule:'share',of,min:[1,10]},{rule:'atLeast',of,k:2},{rule:'any',of},{rule:'all',of},{rule:'none',of},{rule:'only',of},{rule:'test',of,test:l=>l.length>0&&Math.max(...l)%2===0}]) {const w=new Watch([...inp,x]), b=w.on[4]; w.move(of.filter(()=>r(2)),1); on[x.rule]??={on:0,off:0}; if(!b&&w.on[4]) on[x.rule].on++; if(b&&!w.on[4]) on[x.rule].off++;}}
for(const k of ['atLeast','any','all']) assert.equal(on[k].on,0); for(const k of ['share','none','only','test']) assert(on[k].on>0);
console.log(`ok ${steps} steps on 400 random networks match a plain recomputation. ${gained} conclusions appeared, ${lost} fell, ${chain} of them through other conclusions`); console.log('ok withdrawal alone switches these on / off:',JSON.stringify(on));
