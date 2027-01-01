// Every method, every scenario, against oracle.py. Each scenario also reopens the file and asks again.   node verify.mjs [services]
import {execFileSync} from 'node:child_process';
import {mkdtempSync,rmSync,copyFileSync,writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os'; import {join} from 'node:path';
import {SCENARIOS,digest,tally,kind,MASK} from './model.mjs'; import {create,open,step} from './store.mjs'; import {METHODS} from './methods.mjs';
const services=+(process.argv[2]??100), names=Object.keys(METHODS).filter(m=>m!=='shortcut'&&(m!=='rust'||process.env.RUST!=='0')), dir=mkdtempSync(join(tmpdir(),'t')), out={services}; let checks=0;
const spread=(sparse,before)=>{const a=before.slice(); for(let k=0;k<sparse.length;k+=3) {if(before[sparse[k]]!==sparse[k+1]) throw Error('sparse row has the wrong starting point'); a[sparse[k]]=sparse[k+2];} return a;};
for(const mode of ['plain','mixed']) {
  const truth=JSON.parse(execFileSync('python3',['oracle.py',services,mode],{maxBuffer:1e8})), base=join(dir,mode); create(base,services,mode==='mixed').close(); out[mode]={readings:truth.readings,cases:{}};
  for(const [name,steps] of Object.entries(SCENARIOS)) {
    const want=truth.cases[name], seen={}; let wrong=[];
    for(const m of names) {
      const f=join(dir,'x'); for(const e of ['','-wal','-shm']) rmSync(f+e,{force:true}); copyFileSync(base,f); let db=open(f), h=METHODS[m](db), at;
      for(const s of steps) if(s[0]==='ask') at=s[1]; else {step(db,s);h.step(s);}
      const look=()=>{const r=h.full(at); if(digest(r.before,r.after)!==want.sha) throw Error(`${m} is wrong on ${mode}, ${name}`); if(digest(r.before,spread(h.sparse(at),r.before))!==want.sha) throw Error(`${m} sparse is wrong on ${mode}, ${name}`);
        if(h.one&&at===undefined) for(let s=0;s<services;s+=Math.ceil(services/50)) {const o=h.one(s); if(o.x!==r.before[s]||o.y!==r.after[s]) throw Error(`${m} single answer is wrong`);} checks+=2; return r;};
      const r=look(); db.close(); db=open(f); h=METHODS[m](db); look(); seen[m]=r; if(m==='indexed'&&mode==='mixed'&&at===undefined&&!steps.some(s=>s[0]==='late')) {const q=METHODS.shortcut(db).full(); for(let s=0;s<services;s++) for(let w=0;w<2;w++) {const x=r.before[s]&MASK[w],y=r.after[s]&MASK[w],z=q.after[s]&MASK[w]; if(y!==z) wrong.push({service:s,claim:w,right:kind(x,y),shortcut:kind(x,z),verdict_wrong:!y!==!z});}} db.close();
    }
    const r=seen[names[0]], t=tally(r.before,r.after); if(JSON.stringify(Object.entries(t).sort())!==JSON.stringify(Object.entries(want.tally).sort())) throw Error('tally differs');
    if(name==='tenant 0 only'&&want.other_tenants_changed) throw Error('another tenant changed');
    out[mode].cases[name]={...want,...(wrong.length||mode==='mixed'?{one_build_per_service:{wrong_answers:wrong.length,wrong_verdicts:wrong.filter(x=>x.verdict_wrong).length,examples:wrong.filter(x=>x.verdict_wrong).slice(0,3).concat(wrong.slice(0,2))}}:{})};
  }
}
rmSync(dir,{recursive:true}); console.log(`ok ${names.length} methods, ${checks} full and sparse answers match an independent replay of every reading, before and after reopening`);
if(process.argv[3]) writeFileSync(process.argv[3],JSON.stringify(out,null,1)+'\n');
