const assert=require('node:assert/strict'),h=require('./history.cjs');
let checks=0;function eq(a,b){assert.equal(a,b);checks++}
let s=h.initial();eq(h.canFinishM7(s),false);eq(h.historyForM19(s),'unknown');
s=h.transition(s,'reachSafety');eq(s.safe,false);s=h.transition(s,'farewell');eq(s.farewell,false);
s=h.transition(s,'meet');eq(h.historyForM19(s),'met');eq(h.canFinishM7(s),false);
s=h.transition(s,'farewell');eq(s.farewell,false);s=h.transition(s,'reachSafety');eq(h.canFinishM7(s),false);
s=h.transition(s,'farewell');eq(h.canFinishM7(s),true);eq(h.historyForM19(s),'helped');
const save=JSON.stringify(s);eq(h.historyForM19(JSON.parse(save)),'helped');
eq(JSON.stringify(h.transition(JSON.parse(save),'farewell')),save);eq(h.historyForM19(null),'unknown');
eq(h.canFinishM7({version:2,met:true,safe:true,farewell:true}),false);
console.log('PASS '+checks+' Eli history/required encounter/checkpoint contract assertions');
