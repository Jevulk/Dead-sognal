// Shared M7 -> M19 campaign event/checkpoint contract. Calls must originate
// from authored gameplay; this module does not simulate physical safe arrival.
// Scope storage per campaign save slot in production.
function createEliHistory(){
 const initial=()=>({version:2,met:false,safe:false,farewell:false,completed:false});
 const valid=s=>!!s&&s.version===2&&['met','safe','farewell','completed'].every(k=>typeof s[k]==='boolean')&&(!s.safe||s.met)&&(!s.farewell||s.safe)&&(!s.completed||s.farewell);
 const canFinishM7=s=>valid(s)&&s.farewell;
 function transition(state,event){
  if(!valid(state))return null;
  const s={...state};
  if(event==='meet')s.met=true;
  if(event==='reachSafety'&&s.met)s.safe=true;
  if(event==='farewell'&&s.safe)s.farewell=true;
  if(event==='completeM7'&&canFinishM7(s))s.completed=true;
  return s;
 }
 function historyForM19(s){
  // A v1 contract did not record final M7 completion; never manufacture it.
  if(valid(s))return s.completed?'helped':s.met?'met':'unknown';
  if(s?.version===1&&s.met===true&&typeof s.safe==='boolean'&&typeof s.farewell==='boolean'&&(!s.farewell||s.safe))return 'met';
  return 'unknown';
 }
 const decode=raw=>{try{return typeof raw==='string'?JSON.parse(raw):null}catch{return null}};
 function checkpoint(s){return valid(s)?JSON.stringify({version:2,met:s.met,safe:s.safe,farewell:s.farewell,completed:s.completed}):null}
 const storageKey='dead-signal-isolated-eli-history-v2';
 function read(storage,key=storageKey){try{return historyForM19(decode(storage?.getItem(key)))}catch{return 'unknown'}}
 function write(storage,s,key=storageKey){const raw=checkpoint(s);if(!raw)return false;try{storage.setItem(key,raw);return true}catch{return false}}
 // Isolated or production event callers can resume a validated checkpoint.
 function resume(storage,key=storageKey){try{const s=decode(storage?.getItem(key));return valid(s)?JSON.parse(checkpoint(s)):initial()}catch{return initial()}}
 return {initial,valid,transition,canFinishM7,historyForM19,decode,checkpoint,read,write,resume,storageKey};
}
if(typeof module!=='undefined'&&module.exports)module.exports={createEliHistory,...createEliHistory()};
