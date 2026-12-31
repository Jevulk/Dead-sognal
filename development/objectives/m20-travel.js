// R29: regional atlas traversal rehearsal, not calibrated 3D travel.
// M19 remains the immutable source; this separate scoped travel record is
// never a campaign save and never resolves unprovided intelligence.
(function(root,factory){if(typeof module!=='undefined'&&module.exports)module.exports=factory(require('./m20-entry.js'),require('./m20-identification.js'),require('./m20-recovery.js'),require('./m20-encounter.js'));else root.createM20Travel=factory(root.readM20Entry,root.m20Identification,root.m20Recovery,root.m20Encounter)})(typeof globalThis!=='undefined'?globalThis:this,function(readEntry,identification,recovery,encounter){
 const steps=32,report='refuge-report',ethan='ethan-distinction',copy=x=>JSON.parse(JSON.stringify(x)),fail=m=>{throw Error(m)};
 function route(g){
  const a=g?.atlas,f=g?.canvas,keys=['Dam','Spill','Rail'],names=['Hawthorne Dam','Spillway','Refuge'];
  if(!Array.isArray(f)||f.join()!=='780,520'||a.canvas?.join()!==f.join())fail('Atlas frame mismatch');
  const point=p=>Array.isArray(p)&&p.length===2&&p.every((x,i)=>Number.isFinite(x)&&x>=0&&x<=f[i]);
  const pins=keys.map((k,i)=>{const p=a.pins?.[k],c=p?.slice(0,2);if(!point(c)||p[3]!==names[i]||JSON.stringify(c)!==JSON.stringify(g.coordinates?.[names[i]]))fail('Unverified regional anchor');return c});
  function reversed(name){const raw=a.roadWaypoints?.[name];if(typeof raw!=='string'||!raw.trim())fail('Missing existing road segment');return raw.trim().split(/\s+/).map(v=>{const pair=v.split(',');if(pair.length!==2||pair.some(s=>!/^\d+(?:\.\d+)?$/.test(s)))fail('Malformed atlas waypoint');const p=pair.map(Number);if(!point(p))fail('Waypoint outside atlas');return p}).reverse()}
  const points=[pins[0],...reversed('Spill Dam'),pins[1],...reversed('Rail Spill'),pins[2]];
  const lengths=points.slice(1).map((p,i)=>Math.hypot(p[0]-points[i][0],p[1]-points[i][1]));
  if(lengths.some(n=>n<=0))fail('Invalid repeated waypoint');
  const total=lengths.reduce((a,b)=>a+b,0);
  function position(step){if(step===steps)return [...points.at(-1)];let d=step/steps*total;for(let i=0;i<lengths.length;i++){if(d<=lengths[i])return points[i].map((v,j)=>v+(points[i+1][j]-v)*d/lengths[i]);d-=lengths[i]}fail('Invalid traversal position')}
  return {points,frame:[...f],position};
 }
 return function createM20Travel({storage,data,terminalData,geography,id='review'}){
  if(!storage||!/^[-a-zA-Z0-9_]{1,40}$/.test(id))fail('Travel storage unavailable');
  const sourceKey='dead-signal-m19-linked-v1:'+id,key='dead-signal-m20-travel-v1:'+id,source=storage.getItem(sourceKey);
  const entry=readEntry({storage,data,terminalData,geography,id});
  if(entry.status!=='ready'||source===null||storage.getItem(sourceKey)!==source)fail('Verified Dam completion required');
  const road=route(geography),routeIdentity=JSON.stringify(road.points),home=geography.atlas?.pins?.Home;if(!Array.isArray(home)||home[3]!=='Mercer house'||JSON.stringify(home.slice(0,2))!==JSON.stringify(geography.coordinates?.['Mercer residence'])||!home.slice(0,2).every((n,i)=>Number.isFinite(n)&&n>=0&&n<=road.frame[i]))fail('Mercer residence anchor not verified');
  let raw=storage.getItem(key),state;
  function initial(){return {version:1,source,routeIdentity,revision:0,step:0,arrived:false,reviewed:[],recordedGap:false,identification:identification.initial(),recovery:recovery.initial(),encounter:encounter.initial()}}
  function validate(v){if(!v||v.version!==1||v.source!==source||v.routeIdentity!==routeIdentity||!Number.isSafeInteger(v.revision)||v.revision<0||!Number.isInteger(v.step)||v.step<0||v.step>steps||typeof v.arrived!=='boolean'||v.step===steps&&!v.arrived||!Array.isArray(v.reviewed)||new Set(v.reviewed).size!==v.reviewed.length||!v.reviewed.every(x=>[report,ethan].includes(x))||typeof v.recordedGap!=='boolean'||(v.reviewed.length||v.recordedGap)&&!v.arrived||v.recordedGap&&v.reviewed.length!==2)fail('Travel checkpoint incompatible or invalid');if(Object.hasOwn(v,'identification')){identification.validate(v.identification);if(v.identification.attempts&&!v.recordedGap)fail('Identification attempted before review')}if(Object.hasOwn(v,'recovery')){recovery.validate(v.recovery);if(v.recovery.history.length&&v.identification?.result!=='match')fail('Recovery attempted before identification')}if(Object.hasOwn(v,'encounter')){encounter.validate(v.encounter);if(v.encounter.history.length&&!recovery.view(v.recovery??recovery.initial()).ready)fail('Encounter attempted before playback readiness')}return v}
  function ensure(){if(storage.getItem(sourceKey)!==source)fail('Dam checkpoint changed; reopen the travel rehearsal');if(storage.getItem(key)!==raw)fail('Travel checkpoint changed; reload')}
  // Keep old incompatible data intact until explicit reset, including on a new M19 run.
  let blocked=null;try{state=raw===null?initial():validate(JSON.parse(raw))}catch(e){state=null;blocked=e.message}
  function current(){ensure();if(!state)fail(blocked);return state}
  function commit(next){ensure();validate(next);const encoded=JSON.stringify(next);storage.setItem(key,encoded);if(storage.getItem(key)!==encoded)fail('Travel save not confirmed');raw=encoded;state=next;return snapshot()}
  function snapshot(){const s=current(),at=s.step===steps,proof=identification.view(s.identification??identification.initial()),local=recovery.view(s.recovery??recovery.initial()),fight=encounter.view(s.encounter??encounter.initial()),active=s.arrived?{id:null,text:fight.started?fight.objective:proof.matched?local.objective:'Corroborate the medical transport lead',anchor:fight.complete?'Home':'Rail',status:proof.matched?'working local recovery prerequisite; production route unresolved':'working opening objective'}:entry.active;
   return {position:road.position(s.step),route:copy(road.points),frame:copy(road.frame),step:s.step,steps,atRefuge:at,arrived:s.arrived,active,completed:s.arrived?[...entry.completed,{id:'M20-O01',text:'Return to Refuge',mission:20}]:copy(entry.completed),reviewed:[...s.reviewed],recordedGap:s.recordedGap,identification:proof,recovery:local,encounter:fight,destination:fight.complete?{label:'Mercer residence',position:home.slice(0,2),frame:copy(road.frame)}:copy(entry.marker),world:copy(entry.world),evidence:copy(entry.evidence),eliHistory:entry.eliHistory,season:'August 2048 departure context; elapsed time and season staging not assigned'} }
  function move(direction){const s=current();if(direction!==1&&direction!==-1)fail('Invalid movement input');if(direction===-1&&encounter.view(s.encounter??encounter.initial()).committed)fail('Complete the encounter and HAVEN assistance before leaving');if(direction===-1&&recovery.view(s.recovery??recovery.initial()).driving)fail('Park the vehicle before leaving the local rehearsal');const step=Math.max(0,Math.min(steps,s.step+direction));if(step===s.step)return snapshot();return commit({...s,revision:s.revision+1,step,arrived:s.arrived||step===steps})}
  function review(kind){const s=current();if(s.step!==steps||!s.arrived||![report,ethan].includes(kind))fail('Review the available lead at Refuge');if(s.reviewed.includes(kind))return snapshot();return commit({...s,revision:s.revision+1,reviewed:[...s.reviewed,kind]})}
  function recordGap(){const s=current();if(s.step!==steps||s.reviewed.length!==2)fail('Review both existing evidence summaries first');if(s.recordedGap)return snapshot();return commit({...s,revision:s.revision+1,recordedGap:true})}
  function submitIdentification(transfer,inspection){const s=current();if(s.step!==steps||!s.recordedGap)fail('Complete evidence review at Refuge first');const before=s.identification??identification.initial(),next=identification.submit(before,transfer,inspection);if(before.result==='match')return snapshot();return commit({...s,revision:s.revision+1,identification:next})}
 function advanceRecovery(event){const s=current();if(s.step!==steps||s.identification?.result!=='match')fail('Verified sample identification at Refuge required');const next=recovery.advance(s.recovery??recovery.initial(),event);return commit({...s,revision:s.revision+1,recovery:next})}
 function advanceEncounter(event){const s=current();if(s.step!==steps||!recovery.view(s.recovery??recovery.initial()).ready)fail('Complete the Refuge recovery and playback readiness first');const next=encounter.advance(s.encounter??encounter.initial(),event);return commit({...s,revision:s.revision+1,encounter:next})}
 function reset(){ensure();storage.removeItem(key);if(storage.getItem(key)!==null)fail('Travel reset not confirmed');raw=null;state=initial();blocked=null;return snapshot()}
  return {snapshot,move,review,recordGap,submitIdentification,advanceRecovery,advanceEncounter,reset,blocked:()=>blocked};
 };
});
