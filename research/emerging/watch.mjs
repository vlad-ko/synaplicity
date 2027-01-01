// A dependency index that watches both sides of a rule. Every input points to each rule it COULD affect, whether or not that rule holds now.
// It knows nothing about telemetry. A node is an input or a rule over earlier nodes:
//   {input:true, hit, n}              a stored piece of evidence, with optional counts
//   {rule, of:[node numbers], ...}    holds or not, judged only on the inputs still in force
// Rules: share (hits are at least min[0]/min[1] of n), atLeast k, any, all, none, only (exactly one), and test (any function of the surviving inputs)
// Withdrawing evidence can switch share, none, only and test rules ON as well as off.
const COUNTED={atLeast:(c,t,r)=>c>=r.k,any:c=>c>0,all:(c,t)=>c===t,none:c=>c===0,only:c=>c===1};
export class Watch {
  constructor(nodes) {
    const N=nodes.length; this.nodes=nodes.slice(); this.fixed=N; this.room(N);
    const fan=new Uint32Array(N+1); nodes.forEach((x,i)=>{for(const j of x.of??[]) {if(!(j<i)) throw Error('A rule may only use earlier nodes. Circular rules have no single answer.'); fan[j+1]++;}});
    for(let i=0;i<N;i++) fan[i+1]+=fan[i]; this.from=fan; this.to=new Uint32Array(fan[N]); const at=fan.slice();
    nodes.forEach((x,i)=>{for(const j of x.of??[]) this.to[at[j]++]=i;}); this.more=new Map(); // links added later
    for(let i=0;i<N;i++) this.settle(i); this.levels=[];
  }
  room(n) {if(this.on?.length>=n) return; const M=Math.ceil(n*(this.on?1.25:1))+1024; for(const [k,A] of [['on',Uint8Array],['cover',Uint16Array],['rank',Uint16Array],['count',Uint32Array],['hits',Float64Array],['total',Float64Array],['mark',Uint8Array]]) {const a=new A(M); if(this[k]) a.set(this[k]); this[k]=a;}}
  settle(i) {const x=this.nodes[i]; if(x.input) {this.on[i]=this.cover[i]?0:1; return;} let r=0; for(const j of x.of) {r=Math.max(r,this.rank[j]+1); if(this.on[j]) this.take(i,j,1);} this.rank[i]=r; this.on[i]=this.holds(i)?1:0;}
  take(i,j,by) {const x=this.nodes[j]; this.count[i]+=by; if(x.input) {this.hits[i]+=by*(x.hit??0); this.total[i]+=by*(x.n??0);}}
  holds(i) {const x=this.nodes[i]; return x.rule==='share'?this.total[i]>0&&this.hits[i]*x.min[1]>=this.total[i]*x.min[0]:x.rule==='test'?x.test(x.of.filter(j=>this.on[j])):COUNTED[x.rule](this.count[i],x.of.length,x);}
  flip(j,out) { // tell every rule this node feeds
    const by=this.on[j]?1:-1, go=i=>{this.take(i,j,by); if(!this.mark[i]) {this.mark[i]=1; (this.levels[this.rank[i]]??=[]).push(i);}};
    if(j<this.fixed) for(let e=this.from[j];e<this.from[j+1];e++) go(this.to[e]); const m=this.more.get(j); if(m) for(const i of m) go(i);
  }
  // cover or uncover inputs. Returns every rule whose surviving inputs changed, with its verdict before.
  move(inputs,by) {for(const j of inputs) {const old=this.cover[j]; this.cover[j]=old+by; const now=this.cover[j]?0:1; if(now!==this.on[j]) {this.on[j]=now; this.flip(j);}} return this.run();}
  run() {const out=[]; for(let r=1;r<this.levels.length;r++) {const l=this.levels[r]; if(!l) continue; for(let k=0;k<l.length;k++) {const i=l[k]; this.mark[i]=0; const was=this.on[i], is=this.holds(i)?1:0; out.push(i,was); if(is!==was) {this.on[i]=is; this.flip(i);}} l.length=0;} return out;}
  // New evidence for existing rules: [{node, feeds:[rule numbers], covered}]
  arrive(list) {
    const N=this.nodes.length; this.room(N+list.length);
    list.forEach(({node,feeds,covered=0},k)=>{const j=N+k; this.nodes.push(node); this.cover[j]=covered; this.more.set(j,feeds); for(const i of feeds) {this.nodes[i]={...this.nodes[i],of:[...this.nodes[i].of,j]}; if(!this.mark[i]) {this.mark[i]=1;(this.levels[this.rank[i]]??=[]).push(i);}} if(!covered) {this.on[j]=1;this.flip(j);}}); return this.run();
  }
  routes(i) {return this.nodes[i].of.filter(j=>this.on[j]);}
  get bytes() {return [this.on,this.cover,this.rank,this.count,this.hits,this.total,this.from,this.to,this.mark].reduce((t,a)=>t+a.byteLength,0);}
}
// The tempting alternative: keep only what supports a rule that holds today. Smaller, and blind to new conclusions.
export function supportOnly(nodes) {
  const w=new Watch(nodes), kept=new Map(), out=[]; nodes.forEach((x,i)=>{if(x.input) return; if(!w.on[i]) return; for(const j of x.of) if(w.on[j]&&nodes[j].input&&!kept.has(j)) {kept.set(j,out.length);out.push(x.of&&nodes[j]);} kept.set(i,out.length); out.push({...x,of:x.of.filter(j=>w.on[j]).map(j=>kept.get(j))});}); return {nodes:out,kept};
}
