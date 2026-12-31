// Read-only receiving boundary for the M19 linked rehearsal. No M20 success
// event, fabricated prior campaign progress, new geographic pin or save write.
(function(root,factory){if(typeof module!=='undefined'&&module.exports)module.exports=factory(require('./m19-linked-save.js'),require('../m19-terminal/engine.js'));else root.readM20Entry=factory(root.createM19LinkedSave,root.terminalEngine)})(typeof globalThis!=='undefined'?globalThis:this,function(createLinked,terminalEngine){
 const ids=['M19-O01','M19-O02','M19-O03','M19-O04','M19-O05','M19-O06','M20-O01'];
 const expected={schema:1,completedMission:19,world:{hawthorneDamCommunications:'both-banks-acknowledged',supplies:'readiness-confirmed',walter:'alive',eli:'alive'},next:{objective:'Return to Refuge',lead:'medical transport',source:'Refuge',identificationConfirmed:true,identifier:null,destination:null,schedule:null,facilityMarker:null,actionableFamilyEvidence:false}};
 const same=(a,b)=>{if(a===b)return true;if(!a||!b||typeof a!=='object'||typeof b!=='object'||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a),y=Object.keys(b);return x.length===y.length&&x.every(k=>Object.hasOwn(b,k)&&same(a[k],b[k]))};
 function validatePresence(p){return !!p&&['farewell','done'].includes(p.stage)&&['Walter','Eli','Worker A','Worker B'].every(n=>p.actors?.[n]?.name===n&&Array.isArray(p.actors[n].pos)&&p.actors[n].pos.length===2&&p.actors[n].pos.every(Number.isFinite))}
 function marker(geo){
  const p=geo?.atlas?.pins?.Rail,f=geo?.canvas,c=geo?.coordinates?.Refuge;
  if(!Array.isArray(f)||f.join()!=='780,520'||geo.atlas.canvas?.join()!==f.join()||!Array.isArray(p)||p[3]!=='Refuge'||!same(c,p.slice(0,2))||!p.slice(0,2).every((v,i)=>Number.isFinite(v)&&v>=0&&v<=f[i]))throw Error('Refuge map anchor not verified');
  return {anchor:'Rail',label:'Refuge',position:p.slice(0,2),frame:[...f]};
 }
 return function readM20Entry({storage,data,terminalData,geography,id='review'}){
  try{
   const engine=terminalEngine(terminalData),known=terminalData.tokens.map(t=>t.id);
   function validateWorld(w){
    const t=w?.terminal;
    return !!w&&w.stage==='done'&&w.completed===true&&w.failed===false&&w.failedFrom===null&&w.committed===false&&w.dialogue===null&&w.link===true&&w.localTest===false&&w.repair===false&&w.tag===true&&w.farTag===true&&w.supply===true&&w.carrier===true&&w.watcher===false&&Array.isArray(w.enemy)&&w.enemy.length===3&&w.enemy.every(x=>x===false)&&['Jack','Walter','Eli'].every(k=>w.protected?.[k]===true)&&['helped','met','unknown'].includes(w.eliHistory)&&w.carrierJournal?.source==='Refuge'&&w.carrierJournal.identifier===null&&w.carrierJournal.destination===null&&same(w.handoff,expected)&&!!t&&Array.isArray(t.found)&&t.found.length===9&&known.every(x=>t.found.includes(x))&&Array.isArray(t.cells)&&t.cells.length===9&&new Set(t.cells).size===9&&t.turns&&known.every(x=>Number.isInteger(t.turns[x])&&t.turns[x]>=0&&t.turns[x]<=3)&&t.power===true&&t.ack===true&&t.result==='green'&&engine.valid(t);
   }
   // This consumer opens the same R27 source; it never writes or accepts a
   // caller-supplied handoff alone. Completion gates are rechecked independently.
   const linked=createLinked({storage,data,validateWorld,validatePresence,id}),s=linked.inspect();
   if(!s||s.objectives.active!==ids[6]||!same(s.objectives.completed,ids.slice(0,6))||s.view.main?.id!==ids[6]||s.view.main?.anchor!=='Rail'||s.view.main?.text!==expected.next.objective||!same(s.retry.world.handoff,s.resume.world.handoff))throw Error('Complete the Dam farewell first');
   return {status:'ready',active:s.view.main,completed:s.view.completed,marker:marker(geography),world:{...expected.world},evidence:{...expected.next},eliHistory:s.resume.world.eliHistory,origin:{mission:19,season:'August 2048'},arrivalConfirmed:false,seasonTransition:'pending authored travel and season staging'};
  }catch(e){return {status:'blocked',active:null,marker:null,world:null,evidence:null,arrivalConfirmed:false,reason:'No verified completed Hawthorne Dam checkpoint. Finish Mission 19 and save the farewell before continuing.'}}
 };
});
