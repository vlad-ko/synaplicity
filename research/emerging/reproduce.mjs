// The smallest case where setting evidence aside should create a conclusion. Runs on the current engine, unchanged.
// Eleven readings: one slow, ten fast. The rule needs at least 10% slow. One in eleven is not enough. One in ten is.
import assert from 'node:assert/strict';
import {history} from '../../src/history.mjs'; import {prepareClaims} from '../../src/query.mjs';
const d=(text,m={})=>({by:'lab',text,...m}), share=v=>{const [slow,n]=v.map(x=>x.split('/').map(Number)).reduce((a,b)=>[a[0]+b[0],a[1]+b[1]]); return n>0&&slow*10>=n?`${slow}/${n}`:null;};
const rules=new Map([['slow-share-1',share]]), claim={id:'slow',kind:'claim',known:1,data:d('Was this service slow?')};
const parts=[{id:'build-a',kind:'source',known:1,data:d('ten readings, one slow',{value:'1/10'})},{id:'build-b',kind:'source',known:1,data:d('one fast reading',{value:'0/1'})}];
function ask(records,without) {const h=history('lab','tick'), r=h.append({path:'main',parent:null,records}); const x=prepareClaims(h.view(r,{rules}),1)({without}).rows[0]; return `${x.before.status} -> ${x.after.status} (${x.change})`;}
const whole=ask([claim,...parts,{id:'share',kind:'derived',known:1,refs:['build-a','build-b'],data:d('10% slow',{rule:'slow-share-1',supports:'slow'})}],['build-b']);
console.log('Right answer:                       unsupported -> supported');
console.log('Engine, rule over both builds:     ',whole); assert.equal(whole,'unsupported -> unsupported (unchanged)');
const split=ask([claim,...parts,{id:'share',kind:'derived',known:1,refs:['build-a'],data:d('10% slow',{rule:'slow-share-1',supports:'slow'})}],['build-b']);
console.log('Engine, rule over build a alone:   ',split); assert.equal(split,'supported -> supported (unchanged)'); // right afterwards, wrong before
console.log('Every input of a rule is required, so a withdrawal can switch a rule off and never on. No encoding above gives the right answer on both sides.');
