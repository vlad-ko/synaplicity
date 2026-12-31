// Implementation 3: Synaplicity's own SQLite history. The store keeps revisions, sources and withdrawals. This file supplies the policy.
import fs from 'node:fs';
import {openHistory} from '../../src/sqlite.mjs';
import {prepareClaims} from '../../src/query.mjs';
const [file,input]=process.argv.slice(2), list=JSON.parse(fs.readFileSync(input,'utf8'));
const data=(text,more={})=>({by:'storefront',text,...more}), source=(id,text,more)=>({id,kind:'source',known:1,data:data(text,more)});
const claims=[['from-a','live positive originating at A'],['from-b','live positive originating at B'],['copy','the copy is still valid'],['against','live conflict']].map(([id,text])=>({id,kind:'claim',known:1,data:data(text)}));
const via=(id,ref,supports)=>({id,kind:'derived',known:1,refs:[ref],data:data(id,{supports})});
const records={
  A:[source('rec-a','live report'),via('via-a','rec-a','from-a')], B:[source('rec-b','live report'),via('via-b','rec-b','from-b')],
  C:[via('rec-c','rec-a','copy')], D:[source('rec-d','training record')], N:[source('rec-n','conflicting report'),via('via-n','rec-n','against')],
  W:[source('rec-w','withdraws A',{retracts:'rec-a'})], R:[source('rec-r','withdraws W',{retracts:'rec-w'})]};
let db=openHistory(file,'storefront','rules-1'); const pins=[], root=db.append({path:'start',parent:null,records:claims}); // every history forks from one shared root
list.forEach((p,h)=>{ let pin=root; pins.push([...p].map(r=>pin=db.append({path:'h'+h,parent:pin,records:records[r]}))); });
db.close(); db=openHistory(file,'storefront','rules-1'); const h=db.load();
const label=(n,against)=>against?'conflict':n>=2?'corroborated':n?'single':'empty', out=[];
pins.forEach((line,i)=>line.forEach((pin,k)=>{
  const on=new Set(prepareClaims(h.view(pin),1)({without:h.withdrawals(pin,1)}).rows.filter(r=>r.after.status==='supported').map(r=>r.id));
  const o=['from-a','from-b'].filter(x=>on.has(x)).length, m=o+(on.has('copy')?1:0);
  out.push([i,k+1,label(o,on.has('against')),label(m,on.has('against'))]);
}));
db.close(); console.log(JSON.stringify(out));
