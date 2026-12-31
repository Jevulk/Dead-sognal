const assert=require('node:assert/strict'),h=require('./history.cjs');
let checks=0;function eq(a,b){assert.equal(a,b);checks++}
let s=h.initial(),slots=new Map(),storage={getItem:k=>slots.get(k)??null,setItem:(k,v)=>slots.set(k,v)};
eq(h.canFinishM7(s),false);eq(h.historyForM19(s),'unknown');
for(const event of ['reachSafety','farewell','completeM7']){s=h.transition(s,event);eq(h.checkpoint(s),h.checkpoint(h.initial()))}
eq(h.write(storage,s),true);eq(h.read(storage),'unknown');
s=h.transition(h.resume(storage),'meet');eq(h.historyForM19(s),'met');eq(h.canFinishM7(s),false);eq(h.write(storage,s),true);eq(h.read(storage),'met');
s=h.transition(h.resume(storage),'farewell');eq(s.farewell,false);s=h.transition(s,'reachSafety');eq(h.canFinishM7(s),false);
s=h.transition(s,'farewell');eq(h.canFinishM7(s),true);eq(h.historyForM19(s),'met');eq(h.write(storage,s),true);eq(h.read(storage),'met');
s=h.transition(h.resume(storage),'completeM7');eq(h.historyForM19(s),'helped');eq(h.write(storage,s),true);eq(h.read(storage),'helped');
eq(h.checkpoint(h.transition(h.resume(storage),'completeM7')),h.checkpoint(s));
eq(h.read(storage,'separate-slot'),'unknown');eq(h.historyForM19(null),'unknown');
for(const bad of [{version:3,met:true,safe:true,farewell:true,completed:true},{version:2,met:false,safe:true,farewell:true,completed:true},{version:2,met:true,safe:false,farewell:true,completed:true},{version:2,met:true,safe:true,farewell:false,completed:true},{version:2,met:true,safe:true,farewell:true,completed:'true'}]){
 eq(h.historyForM19(bad),'unknown');eq(h.canFinishM7(bad),false);eq(h.checkpoint(bad),null);eq(h.transition(bad,'meet'),null);eq(h.write(storage,bad),false);
}
eq(h.read(storage),'helped');eq(h.historyForM19({version:1,met:true,safe:true,farewell:true}),'met');eq(h.historyForM19({version:1,met:true,safe:false,farewell:true}),'unknown');
storage.setItem(h.storageKey,'{invalid');eq(h.read(storage),'unknown');eq(h.checkpoint(h.resume(storage)),h.checkpoint(h.initial()));
let unavailable={getItem(){throw Error('blocked')},setItem(){throw Error('blocked')}};eq(h.read(unavailable),'unknown');eq(h.write(unavailable,s),false);eq(h.checkpoint(h.resume(unavailable)),h.checkpoint(h.initial()));
console.log('PASS '+checks+' Eli history/required encounter/checkpoint contract assertions');
