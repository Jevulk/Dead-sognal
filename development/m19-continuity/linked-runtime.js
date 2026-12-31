// Browser runtime bridge; uses authored checkpoints, never changes existing
// failure rollback. Manual save is offered only at safe stable moments.
let damLinked=null,damSaveMessage='Checkpoint storage unavailable; this session remains playable.';
const damStages=['home','travel','talk','warning','combat','after','tag','cross','puzzle','ack','return','farewell','done'];
function validateDamWorld(w){
 if(!w||!damStages.includes(w.stage)||w.failed!==false||w.failedFrom!==null||!Number.isFinite(w.pos?.x)||!Number.isFinite(w.pos?.y)||!walkable(w.pos.x,w.pos.y))return false;
 const i=damStages.indexOf(w.stage),t=w.terminal,known=terminalData.tokens.map(t=>t.id);
 if(!['committed','watcher','tag','cluePresented','farTag','link','supply','carrier','completed','localTest','repair','workerBriefed','inspectionResumed','notice'].every(k=>typeof w[k]==='boolean'))return false;
 if(!Array.isArray(w.enemy)||w.enemy.length!==3||!w.enemy.every(x=>typeof x==='boolean')||!['Jack','Walter','Eli'].every(k=>w.protected?.[k]===true))return false;
 if(w.committed!==(i>=2&&i<12)||w.completed!==(i===12)||w.link!==(i>=10)||w.tag!==(i>=7)||w.farTag!==(i>=8)||w.repair!==(i>=7&&i<=9)||w.localTest!==(i===9)||w.supply!==(i>=11))return false;
 if(i>=5&&w.enemy.some(Boolean)||i<4&&!w.watcher||i>=4&&w.watcher||i<7&&w.cluePresented||i>=7&&!w.cluePresented)return false;
 if(!['helped','met','unknown'].includes(w.eliHistory)||!Object.hasOwn(hintLimits,w.hintMode)||!['Atlas','Jack’s map'].includes(w.mapView)||!Array.isArray(w.history)||!w.history.every(x=>typeof x==='string')||typeof w.line!=='string')return false;
 if(!t||!Array.isArray(t.found)||new Set(t.found).size!==t.found.length||!t.found.every(x=>known.includes(x))||!Array.isArray(t.cells)||t.cells.length!==9||!t.cells.every(x=>x===null||t.found.includes(x))||new Set(t.cells.filter(Boolean)).size!==t.cells.filter(Boolean).length||!t.turns||Object.keys(t.turns).length!==t.found.length||!t.found.every(x=>Number.isInteger(t.turns[x])&&t.turns[x]>=0&&t.turns[x]<=3))return false;
 if(typeof t.power!=='boolean'||typeof t.ack!=='boolean'||t.ack!==w.link||t.result!==(t.power?(te.valid(t)?'green':'red'):'off')||w.link&&(!t.power||t.result!=='green')||w.localTest&&(!t.power||t.result!=='green')||i<7&&t.found.length||i<8&&t.cells.some(Boolean))return false;
 if(!Number.isInteger(t.hints)||t.hints<0||t.hints>hintLimits[w.hintMode]||!Array.isArray(w.hintNotes)||w.hintNotes.length!==t.hints||!w.hintNotes.every(x=>typeof x==='string')||(w.selected!==null&&!t.found.includes(w.selected)))return false;
 if(w.dialogue!==null){const d=w.dialogue,route={radio:['home','travel'],workerBrief:['travel','travel'],recognized:['talk','talk'],introduction:['talk','talk'],inspection:['talk','warning'],postbattle:['after','tag'],bench:['tag','cross'],far:['cross','puzzle'],ack:['ack','return'],supplies:['return','farewell'],farewell:['farewell','done']};if(!d||!Object.hasOwn(scenes,d.id)||route[d.id]?.[0]!==w.stage||route[d.id]?.[1]!==d.next||!Number.isInteger(d.index)||d.index<0||d.index>=scenes[d.id].length+(d.id==='postbattle'?w.deferredInspection?.lines?.length??0:d.id==='supplies'&&w.eliHistory==='helped'?4:0))return false}
 if(w.carrier!==!!w.carrierJournal||w.carrier&&(w.carrierJournal.source!=='Refuge'||w.carrierJournal.identifier!==null||w.carrierJournal.destination!==null)||i===12&&(!w.carrier||!w.carrierJournal||w.handoff?.completedMission!==19||w.handoff?.next?.objective!=='Return to Refuge'||w.handoff?.next?.actionableFamilyEvidence!==false||w.handoff?.next?.identifier!==null||w.handoff?.next?.destination!==null)||i<12&&w.handoff!==null)return false;
 return true;
}
const finitePoint=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite);
function validateDamPresence(p){
 if(!p||!p.actors||!['Walter','Eli','Worker A','Worker B'].every(n=>{const a=p.actors[n];return a?.name===n&&finitePoint(a.pos)&&finitePoint(a.goal)&&Array.isArray(a.route)&&a.route.every(finitePoint)&&Number.isInteger(a.index)&&a.index>=0&&a.index<=a.route.length&&['delay','speed','heading','phase','gesture','breath'].every(k=>Number.isFinite(a[k]))})||!p.jack||!['phase','weight','heading','speed'].every(k=>Number.isFinite(p.jack[k]))||!Number.isFinite(p.time)||!Number.isFinite(p.pointProgress)||!Number.isFinite(p.resyncs))return false;
 return damStages.includes(p.stage)&&typeof p.jack.mode==='string';
}
function damPair(w,p){return {world:copy(w),presence:copy(p)}}
function persistDam(retry=checkpoint,resume=checkpoint,resumePresence=checkpointPresence){
 if(!damLinked||!retry)return false;
 try{damLinked.write(damPair(retry,checkpointPresence),damPair(resume,resumePresence));damSaveMessage='Last linked checkpoint saved.';return true}catch(e){damSaveMessage='Checkpoint not saved; last confirmed record retained. '+e.message;return false}
}
function saveDamPosition(){
 if(!checkpoint||s.failed||s.dialogue||powerBusy()||!['travel','after','tag','cross','puzzle','return','farewell','done'].includes(s.stage)){damSaveMessage='Save position is available between conversations and interactions, outside active combat.';update();return false}
 const ok=persistDam(checkpoint,s,presence.snapshot());update();return ok;
}
function initDamLinked(){
 try{if(!window.localStorage)return;damLinked=createM19LinkedSave({storage:window.localStorage,data:m19ObjectiveData,validateWorld:validateDamWorld,validatePresence:validateDamPresence});const saved=damLinked.inspect();
  if(saved){s=copy(saved.resume.world);checkpoint=copy(saved.retry.world);checkpointPresence=copy(saved.retry.presence);presence.restoreSnapshot(saved.resume.presence,s);damSaveMessage='Linked rehearsal restored.';if(s.stage==='home'){s.eliHistory=initialEliHistory();checkpoint.eliHistory=s.eliHistory;persistDam()}}
  else{damLinked.write(damPair(s,presence.snapshot()));damSaveMessage='New linked rehearsal checkpoint saved.'}
 }catch(e){damSaveMessage='Unable to open linked checkpoint; existing record preserved. '+e.message}
}
function clearDamLinked(){
 if(!damLinked)return true;
 try{damLinked.reset();return true}catch(e){damSaveMessage='Unable to reset checkpoint; reload first. '+e.message;update();return false}
}
