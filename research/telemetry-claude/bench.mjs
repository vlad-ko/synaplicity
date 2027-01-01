// Time every method, one fresh process per measurement set. No timing is kept unless its answers match oracle.py at the same size.
//   node bench.mjs 10000 results/bench.jsonl      full run      node bench.mjs 100 /tmp/smoke.jsonl      smoke
// Warm figures: 30 repeats after 5 warmups. Engine notices pile up, so its durable cycle uses 10 after 2.
import {execFileSync} from 'node:child_process'; import {appendFileSync,writeFileSync,copyFileSync,mkdtempSync,rmSync,statSync,readFileSync} from 'node:fs';
import {tmpdir,cpus} from 'node:os'; import {join} from 'node:path';
import {BUCKETS,C,allRows,changedRows,digest,kind,summarise} from './model.mjs'; import {create,open,step} from './store.mjs'; import {METHODS,js,native} from './methods.mjs'; import {attach,load,lostRoutes,masks} from './engine.mjs';
const T=()=>performance.now(), CASES={'builds under 1':'one','builds under 10':'ten','builds under 100':'hundred','tenant 0 only':'tenant'};
const peak=()=>Math.round(+readFileSync('/proc/self/status','utf8').match(/VmHWM:\s+(\d+)/)[1]/1024), size=f=>['','-wal'].reduce((t,e)=>{try{return t+statSync(f+e).size;}catch{return t;}},0);
function warm(f,n=30,w=5) {const l=[]; for(let i=-w;i<n;i++) {const t=T(); f(); if(i>=0) l.push(T()-t);} l.sort((a,b)=>a-b); const q=p=>+l[Math.min(n-1,Math.ceil(p*n)-1)].toFixed(4); return {p50:q(.5),p95:q(.95),max:q(1)};}
const say=r=>console.log(JSON.stringify(r)), need=(a,b,m)=>{if(a!==b) throw Error('wrong answer: '+m);};
const spread=(d,x)=>{const a=x.slice(); for(let k=0;k<d.length;k+=3) a[d[k]]=d[k+2]; return a;};
const W={
  // Everything for one method and one correction, in one process that opens an existing uncorrected file.
  method([f,m,name,sha]) {
    let t=T(); const db=open(f),h=METHODS[m](db); const setup=T()-t, id=C[CASES[name]].id, r={method:m,case:name,setup_ms:+setup.toFixed(1),arrays_mb:+(h.bytes/1e6).toFixed(2)};
    const put=s=>{step(db,s);h.step(s);}; let d;
    const cyc=[]; for(let i=-5;i<30;i++) {t=T(); put(['add',id]); d=h.sparse(); const e=T()-t; if(i>=0) cyc.push(e); put(['drop',id]);} cyc.sort((a,b)=>a-b); r.correct_and_report={p50:+cyc[14].toFixed(3),p95:+cyc[28].toFixed(3),max:+cyc[29].toFixed(3)};
    const pure=[]; for(let i=-5;i<30;i++) {step(db,['add',id]); t=T(); h.step(['add',id]); d=h.sparse(); const e=T()-t; if(i>=0) pure.push(e); put(['drop',id]);} pure.sort((a,b)=>a-b); r.without_disk={p50:+pure[14].toFixed(3),p95:+pure[28].toFixed(3)};
    put(['add',id]); const a=h.full(); need(digest(a.before,a.after),sha,m); need(digest(a.before,spread(h.sparse(),a.before)),sha,m+' sparse');
    r.read_all=warm(()=>h.full()); r.read_changes=warm(()=>h.sparse()); d=h.sparse(); r.changed_services=d.length/3;
    if(h.one) {let s=0; r.one_service=warm(()=>h.one(s=(s+7)%a.after.length));}
    r.output_all=warm(()=>allRows(a.before,a.after)); r.output_changes=warm(()=>changedRows(d)); r.bytes_all=JSON.stringify(allRows(a.before,a.after)).length; r.bytes_changes=JSON.stringify(changedRows(d)).length; r.changed_claims=changedRows(d).length;
    r.peak_mb=peak(); db.close(); r.file_mb=+(size(f)/1e6).toFixed(2); say(r);
  },
  // A new process that finds the correction already stored. First answer includes opening the file and building whatever the method keeps.
  reopen([f,m,name,sha]) {const t=T(), db=open(f),h=METHODS[m](db); const d=h.sparse(); const first=T()-t, a=h.full(); need(digest(a.before,a.after),sha,m); need(digest(a.before,spread(d,a.before)),sha,m+' sparse'); let s; const u=T(); if(h.one) s=h.one(7); say({method:m,case:name,reopen_to_changes_ms:+first.toFixed(1),peak_mb:peak()});},
  single([f,m]) {const t=T(),db=open(f),h=METHODS[m](db); h.one(7); say({method:m,reopen_to_one_service_ms:+(T()-t).toFixed(1)});},
  base([services,mixed,lang]) {
    services=+services; const t=T(); let n=0; if(lang==='rust') {const out=new Uint32Array(services*BUCKETS); n=native().summarise(services,out); const g=summarise(Math.min(services,100),false); g.slow.forEach((x,i)=>need(x,out[i],'rust counts'));} else {summarise(services,mixed==='mixed'); n=services*BUCKETS*1000;} say({ingest:lang,mode:mixed,readings:n,summarise_ms:+(T()-t).toFixed(0)});
  },
  store([f,services,mixed]) {const g=summarise(+services,mixed==='mixed'), t=T(), db=create(f,+services,mixed==='mixed',g); db.exec('PRAGMA wal_checkpoint(TRUNCATE)'); const ms=T()-t, n=db.prepare('SELECT count(*) n FROM evidence').get().n; db.close(); say({store:mixed,stored_groups:n,write_ms:+ms.toFixed(0),file_mb:+(size(f)/1e6).toFixed(2),peak_mb:peak()});},
  // Raw rows, kept for a size the disk can take, to show what summarising saves and that the answers agree.
  async raw([dir,sha]) {const {duration,buildAt}=await import('./model.mjs'); const f=join(dir,'raw'), db=open(f); db.exec('CREATE TABLE reading(service INT,bucket INT,i INT,build INT,ms INT,PRIMARY KEY(service,bucket,i)) WITHOUT ROWID; CREATE INDEX by_build ON reading(bucket,build,service); BEGIN'); const q=db.prepare('INSERT INTO reading VALUES(?,?,?,?,?)'); let t=T();
    for(let s=0;s<100;s++) for(let b=0;b<10;b++) for(let i=0;i<1000;i++) q.run(s,b,i,buildAt(s,i,false),duration(s,b,i,false)); db.exec('COMMIT; PRAGMA wal_checkpoint(TRUNCATE)'); const w=T()-t; const {probed}=await import('./model.mjs');
    const ask=x=>{const m=new Uint16Array(100).map((_,s)=>probed(s)?1024:0); for(const r of db.prepare(`SELECT service,bucket FROM reading WHERE NOT(${x?'bucket IN(4,5) AND build<10':'0'}) GROUP BY service,bucket HAVING sum(ms>=500)*10>=count(*)`).all()) m[r.service]|=1<<r.bucket; return m;};
    need(digest(ask(false),ask(true)),sha,'raw rows'); say({raw_rows:1e5*10,write_ms:+w.toFixed(0),file_mb:+(size(f)/1e6).toFixed(1),recompute:warm(()=>ask(true),10,2)}); db.close();},
  engine([dir,src,name,sha]) {
    const db=open(src),h=js(db), before=h.full().before, f=join(dir,'engine'); rmSync(f,{force:true}); let t=T(); const records=load(f,before), write=T()-t, clean=size(f); t=T(); const e=attach(f), opened=T()-t, c=['add',C[CASES[name]].id];
    const route=[]; let after,lost; for(let i=0;i<12;i++) {step(db,c); t=T(); h.step(c); after=h.full().after; lost=lostRoutes(before,after); if(i>1) route.push(T()-t); step(db,['drop',c[1]]);h.step(['drop',c[1]]);} route.sort((a,b)=>a-b);
    const r=e.ask(lost), B=masks(r.rows,before.length,'before'),A=masks(r.rows,before.length,'after'); need(digest(B,A),sha,'engine');
    const names={lost:'lost','fewer-routes':'fewer routes',unchanged:'unchanged'}; for(const x of r.rows) {const [s,w]=x.id.slice(1).split('-').map(Number),m=[0b10000111111,0b11111110000][w]; need(names[x.change],kind(before[s]&m,after[s]&m),'engine change');}
    const out={method:'synaplicity',case:name,records,notices:lost.length,load_ms:+write.toFixed(0),setup_ms:+opened.toFixed(0),application_finds_routes:{p50:+route[4].toFixed(2)},read_all:warm(()=>e.ask(lost)),file_mb:+(clean/1e6).toFixed(2)};
    const l=[]; for(let i=0;i<12;i++) {t=T(); const ids=e.write(lost), gone=e.now(); const x=e.ask(gone); const ms=T()-t; need(gone.length,lost.length,'engine notices'); if(i>1) l.push(ms); e.write(ids);} l.sort((a,b)=>a-b); out.correct_and_report={p50:+l[4].toFixed(1),p95:+l[9].toFixed(1)}; out.peak_mb=peak(); e.close(); say(out);
  }
};
if(W[process.argv[2]]) await W[process.argv[2]](process.argv.slice(3));
else {
  const services=+process.argv[2],file=process.argv[3],dir=mkdtempSync(join(tmpdir(),'tele')), run=(...a)=>JSON.parse(execFileSync(process.execPath,['--no-warnings',import.meta.filename,...a.map(String)],{maxBuffer:1e8})), log=r=>{const l=JSON.stringify(r); appendFileSync(file,l+'\n'); console.log(l.slice(0,330));};
  writeFileSync(file,''); log({host:cpus()[0].model,cores:cpus().length,node:process.version,rust:execFileSync('rustc',['-V']).toString().trim(),services});
  for(const mode of ['plain','mixed']) {
    const truth=JSON.parse(execFileSync('python3',['oracle.py',services,mode],{maxBuffer:1e8})); const f=join(dir,mode); log(run('base',services,mode,'js')); if(mode==='plain') log(run('base',services,mode,'rust')); log(run('store',f,services,mode));
    for(let round=0;round<3;round++) for(const name of Object.keys(CASES)) {
      const ms=['scan','indexed','js','rust'], order=[...ms.slice(round),...ms.slice(0,round)], sha=truth.cases[name].sha, x=join(dir,'x'), fresh=()=>{for(const e of ['','-wal','-shm']) rmSync(x+e,{force:true}); copyFileSync(f,x);};
      for(const m of order) {fresh(); log({mode,round,...run('method',x,m,name,sha)}); fresh(); const d=open(x); step(d,['add',C[CASES[name]].id]); d.close(); log({mode,round,...run('reopen',x,m,name,sha)}); if(name==='builds under 1'&&m!=='scan') log({mode,round,...run('single',x,m)});}
      if(mode==='plain') {fresh(); log({mode,round,...run('engine',dir,x,name,sha)});}
    }
  }
  const small=JSON.parse(execFileSync('python3',['oracle.py',100,'plain'])); log(run('raw',dir,small.cases['builds under 10'].sha)); rmSync(dir,{recursive:true});
}
