// Synaplicity's own engine on the same questions. Called by engine.py, which writes the input and checks the answers.
import fs from 'node:fs';
import {openHistory} from '../../src/sqlite.mjs';
import {prepareClaims} from '../../src/query.mjs';
const [file,input]=process.argv.slice(2), {sources,derived,claims,script,reads,later}=JSON.parse(fs.readFileSync(input,'utf8'));
const now=()=>performance.now(), med=l=>+[...l].sort((a,b)=>a-b)[l.length>>1].toFixed(3), d=(text,m={})=>({by:'lab',text,...m}), out={};
const claimed=new Map(claims.map(([c,xs])=>[c,xs])), supports=new Map(); for(const [c,xs] of claims) for(const x of xs) supports.set(x,'c'+c);
let db=openHistory(file,'lab','tick'), t=now();
const base=[...claims.map(([c])=>({id:'c'+c,kind:'claim',known:1,data:d('q')})),...sources.map(s=>({id:'s'+s,kind:'source',known:1,data:d('r')})),
  ...derived.map(([x,refs])=>({id:'x'+x,kind:'derived',known:1,refs:refs.map(r=>(isSource(r)?'s':'x')+r),data:d('v',supports.has(x)?{supports:supports.get(x)}:{})}))];
function isSource(r){return (r-1)%100<30;}
const pins=new Map([[0,db.append({path:'main',parent:null,records:base})]]), notice=new Map(); out.setup_ms=+(now()-t).toFixed(0);
const write=([s,path,parent,rev,down],i)=>{ // a restoration withdraws the notice that withdrew the source
  const id='w'+rev, target=down?'s'+s:notice.get(s); notice.set(s,id);
  const rowsAt=now(); pins.set(rev,db.append({path:path?'f'+path:'main',parent:pins.get(parent),records:[{id,kind:'source',known:1,data:d('correction',{retracts:target})}]})); return now()-rowsAt; };
out.write_ms=med(script.map(write)); db.close(); out.file_mb=+(fs.statSync(file).size/1e6).toFixed(1);
t=now(); db=openHistory(file,'lab','tick'); let h=db.load(); out.open_ms=+(now()-t).toFixed(1);
const ask=rev=>prepareClaims(h.view(pins.get(rev)),1)({without:h.withdrawals(pins.get(rev),1)}).rows;
const answers=[], cold=[]; for(const [c,rev] of reads.slice(0,20)){t=now(); answers.push(ask(rev).find(r=>r.id==='c'+c).after.status==='supported'?0:1); cold.push(now()-t);} out.claim_at_pin_ms=med(cold);
// Only corrections follow the first revision, so its graph can be reused with each pin's own withdrawals.
t=now(); const reuse=prepareClaims(h.view(pins.get(0)),1); out.prepare_ms=+(now()-t).toFixed(1); const warm=[], again=[];
for(const [c,rev] of reads){t=now(); again.push(reuse({without:h.withdrawals(pins.get(rev),1).filter(x=>x[0]==='s')}).rows.find(r=>r.id==='c'+c).after.status==='supported'?0:1); warm.push(now()-t);} out.reused_ms=med(warm);
const raw=[], names=reads.map(([,rev],i)=>['s'+sources[i*7919%sources.length],pins.get(rev)]); for(const [id,pin] of names){t=now(); if(!h.get(pin,id)) throw Error('missing'); raw.push(now()-t);} out.get_us=med(raw)*1e3;
t=now(); const fast=h.prepareGet(); out.prepare_get_ms=+(now()-t).toFixed(1); const ix=[]; for(const [id,pin] of names){t=now(); if(!fast(pin,id)) throw Error('missing'); ix.push(now()-t);} out.prepared_get_us=med(ix)*1e3;
out.peak_mb=Math.round(process.resourceUsage().maxRSS/1024); db.close(); console.log(JSON.stringify({...out,answers,again}));
