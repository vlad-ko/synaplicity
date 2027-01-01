// Research only. The four bits index the public toy worlds 00, 01, 10, 11.
// Never export a raw world mask or a global revision to a restricted client.
import assert from 'node:assert/strict';

const fields = ['dataset','revision','window','knownAt','model','view','basis','weights'];
const scope = {dataset:'shop',revision:'r1',window:'day1',knownAt:1,
  model:'v1',view:'oncall',basis:'xy-v1',weights:'uniform-on-feasible'};
const size = x => x.toString(2).replaceAll('0','').length;
const wire = x => JSON.parse(JSON.stringify(x));

function packet(expr, feasible, truth, context=scope) {
  const yes = truth & feasible;
  const n = size(feasible);
  return {context,expr,feasible,yes,
    verdict: !n ? 'conflict' : yes===feasible ? 'established' : !yes ? 'refuted' : 'open',
    mass: n ? {method:'finite-uniform',numerator:size(yes),denominator:n} : null};
}

function combine(a,b,op) {
  // Trusted packets from this producer. This illustrates the context check,
  // not schema validation, access control or a general expression parser.
  if (fields.some(k=>a.context[k] == null || a.context[k]!==b.context[k]) ||
      a.feasible!==b.feasible) throw Error('incompatible scope');
  if (!['and','or'].includes(op)) throw Error('unknown operator');
  return packet([op,a.expr,b.expr],a.feasible,
    op==='and' ? a.yes & b.yes : a.yes | b.yes,a.context);
}

// Partition possible worlds by the outcome of the pending record.
function settlement(p, observable) {
  if (p.verdict!=='open') return p.verdict;
  const groups=[observable,15^observable].map(m=>m&p.feasible).filter(Boolean);
  const settled=groups.filter(g=>(g&p.yes)===g || !(g&p.yes)).length;
  return settled===0?'none':settled===groups.length?'all':'some';
}

function exhaustive() {
  const result={comparisons:0,wrongProducts:0,independentLostVerdicts:0,
    settlement:{none:0,some:0,all:0}};
  for(let f=1;f<16;f++) for(let a=0;a<16;a++) for(let b=0;b<16;b++) {
    const left=wire(packet('a'+a,f,a)),right=wire(packet('b'+b,f,b));
    const pairs=[];
    for(let i=0;i<4;i++) if(Math.floor(f/2**i)%2)
      pairs.push([Math.floor(a/2**i)%2,Math.floor(b/2**i)%2]);
    const l=pairs.map(p=>p[0]),r=pairs.map(p=>p[1]);
    if(new Set(l).size===2) {
      const flags=[...new Set(r)].map(v=>new Set(pairs.filter(p=>p[1]===v).map(p=>p[0])).size===1);
      const expected=flags.every(Boolean)?'all':flags.some(Boolean)?'some':'none';
      assert.equal(settlement(left,b),expected);
      result.settlement[expected]++;
    }
    for(const op of ['and','or']){
      const out=wire(combine(left,right,op));
      const evalPair=([x,y])=>op==='and'?x*y:Math.max(x,y);
      const direct=pairs.map(evalPair);
      const yes=direct.filter(Boolean).length;
      assert.equal(out.mass.numerator,yes);
      assert.equal(out.mass.denominator,pairs.length);
      assert.equal(out.verdict,!yes?'refuted':yes===pairs.length?'established':'open');
      if(op==='and' && yes*pairs.length!==l.filter(Boolean).length*r.filter(Boolean).length)
        result.wrongProducts++;
      const free=l.flatMap(x=>r.map(y=>evalPair([x,y])));
      if(new Set(free).size>new Set(direct).size) result.independentLostVerdicts++;
      result.comparisons++;
    }
  }
  return result;
}

function histories(){
  const X=12,Y=10; // X true in 10 and 11. Y true in 01 and 11.
  const timelines=[];
  for(const [wiring,allowed] of [['copies',9],['opposite',6],['separate',15]]){
    const results=[allowed,allowed&X,allowed&X&(15^Y)].map((f,i)=>{
      const ctx={...scope,model:wiring,revision:'r'+(i+1),knownAt:i+1};
      const a=packet('A',f,X,ctx),b=packet('B',f,Y,ctx);
      return [b.verdict,combine(a,b,'and').verdict,packet('different',f,X^Y,ctx).verdict];
    });
    timelines.push(results);
  }
  assert.deepEqual(timelines.map(t=>t[0][2]),['refuted','established','open']);
  assert.deepEqual(timelines.map(t=>t[1][0]),['established','refuted','open']);
  assert.deepEqual(timelines.map(t=>t[2][0]),['conflict','refuted','refuted']);
  assert.equal(packet('B',0,Y).mass,null);
  // M0, one-way Y implies X, equality, and equality after Y arrives.
  const stages=[15,13,9,8].map(f=>settlement(packet('X',f,X),Y));
  assert.deepEqual(stages,['none','some','all','established']);
  assert.equal(settlement(packet('X',15,X),Y),'none');
  const p=wire(packet('X',15,X));
  for(const k of fields)
    assert.throws(()=>combine(p,{...p,context:{...scope,[k]:'changed'}},'and'),/scope/);
  assert.throws(()=>combine(p,packet('Y',9,Y),'and'),/scope/);
  return {timelines,stages,rejections:fields.length+1};
}

// The trusted host supplies capabilities independently of any hidden alert.
// This example asks whether there were ZERO alerts globally.
function publicAnswer(events, grantGlobalCoverage){
  const visible=events.filter(e=>e.public || grantGlobalCoverage);
  if(visible.length) return {verdict:'refuted',basis:'visible-witness'};
  if(!grantGlobalCoverage) return {verdict:'open',scope:'visible-only'};
  return {verdict:'established',basis:'covered-window'};
}

function privacy(){
  const empty=[],secret=[{public:false}];
  const limited=publicAnswer(empty,false);
  assert.equal(JSON.stringify(limited),JSON.stringify(publicAnswer(secret,false)));
  assert.equal(publicAnswer(empty,true).verdict,'established');
  assert.equal(publicAnswer(secret,true).verdict,'refuted');
  assert.equal(publicAnswer([{public:true}],false).verdict,'refuted');
  return limited;
}
console.log(JSON.stringify({grid:exhaustive(),...histories(),limited:privacy()},null,2));
