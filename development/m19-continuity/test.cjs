// Execute existing full R14/R16 mission walkthrough against R19 derived script,
// plus delayed event and cancel/recovery assertions. No browser/device claim.
const fs=require('node:fs'),path=require('node:path'),Module=require('node:module');
let source=fs.readFileSync(path.join(__dirname,'../m19-vertical-slice/test.cjs'),'utf8');
function replace(a,b){if(!source.includes(a))throw Error('test source changed '+a.slice(0,70));source=source.replace(a,b)}
replace("const state=t.state;","const state=t.state;const rawPlace=t.placeToken,rawRotate=t.rotateToken,rawRemove=t.removeToken;function finishContact(fn,...args){let ok=fn(...args);if(ok)t.powerTick(1500);return ok}t.placeToken=(i)=>finishContact(rawPlace,i);t.rotateToken=()=>finishContact(rawRotate);t.removeToken=()=>finishContact(rawRemove);");
replace("const geom=require('../m19-physical/geometry.json');", "const geom=require('../m19-physical/geometry.json');const candidate=require('../m19-powerhouse/candidate.json');for(const p of candidate.footprints){const [a,b,c,d]=p.rect;eq(t.walkable((a+c)/2,(b+d)/2),false);eq(t.walkable(c+.65,(b+d)/2),true)}for(const p of Object.values(candidate.required_locations))eq(t.walkable(...p),true);");
replace("t.action();for(let i=0;i<6;i++)t.warnStep();eq(state().stage,'combat');eq(state().watcher,false);",`
t.action();finish();eq(state().stage,'warning');eq(t.encounterState().ground.length,3);eq(t.encounterState().ground.every(g=>g.pos[0]>=200),true);eq(t.encounterState().observer!==null,true);
eq(state().watcher,true);eq(state().watcherDestroyedBy,null);
t.encounterTick(.9);eq(state().warningIndex,1);eq(state().history.at(-1).includes('Hostile contacts'),true);
t.encounterTick(1.4);eq(state().warningIndex,2);eq(state().line.includes('Ground contacts: three. Aerial contact: one.'),true);
let p0=state().pos;t.move(.1,0);eq(state().pos.x>p0.x,true);
t.encounterTick(10);eq(state().stage,'warning');eq(state().watcher,true);
t.death('Eli');eq(state().failed,true);t.encounterTick(60);eq(state().watcher,true);t.restore();eq(state().stage,'warning');eq(t.encounterState().elapsed,0);eq(state().watcher,true);eq(state().watcherDestroyedBy,null);
for(let i=0;i<5;i++)t.warnStep();eq(state().stage,'warning');eq(state().watcher,true);eq(state().line.includes('Transmitting threat data'),true);
t.warnStep();eq(state().stage,'combat');eq(state().watcher,false);eq(state().watcherDestroyedBy,'Sentinel 1');eq(state().history.filter(x=>x.includes('destroys the Watcher')).length,1);eq(t.encounterState().ground.every(g=>g.pos[0]>0),true);
t.encounterTick(60);eq(t.encounterState().observer,null);eq(state().stage,'combat');eq(state().enemy.filter(Boolean).length,3);
for(let i=0;i<=3000;i++){let sample=t.encounterSample(i*.02);for(const p of sample.ground)eq(t.walkable(...p),true,'ground proxy clearance '+i+' '+p);}
for(let i=0;i<3;i++)eq(JSON.stringify(t.encounterState().ground[i].pos),JSON.stringify([t.roster[i].x,t.roster[i].y]));
`);
replace("for(let [i,[id,r]] of sol[0].entries())", `
const id0=sol[0][0][0],id1=sol[0][1][0];
eq(t.selectToken(id0),true);eq(rawPlace(0),true);eq(t.powerBusy(),true);eq(t.contactState().kind,'place');eq(state().terminal.cells[0],null);t.powerTick(374);eq(t.contactState().gripped,false);t.powerTick(375);eq(t.contactState().gripped,true);eq(state().terminal.cells[0],null);
eq(t.selectToken(id1),false);eq(rawRotate(),false);eq(rawRemove(),false);eq(t.powerTerminal(),false);let lock=state().pos;t.move(.2,0);eq(state().pos.x,lock.x);t.powerTick(1041);eq(state().terminal.cells[0],null);t.powerTick(1042);eq(state().terminal.cells[0],id0);eq(state().terminal.turns[id0],0);t.powerTick(1042);eq(state().terminal.cells[0],id0);eq(t.powerBusy(),true);t.powerTick(1500);eq(t.powerBusy(),false);
eq(rawRotate(),true);t.powerTick(1041);eq(state().terminal.turns[id0],0);t.powerTick(1042);eq(state().terminal.turns[id0],1);t.powerTick(1042);eq(state().terminal.turns[id0],1);t.powerTick(1500);
eq(rawRemove(),true);t.powerTick(1124);eq(state().terminal.cells[0],id0);t.powerTick(1125);eq(state().terminal.cells[0],null);t.powerTick(1500);eq(state().terminal.found.includes(id0),true);
for(let j=0;j<3;j++)eq(t.rotateToken(),true);eq(state().terminal.turns[id0],0);
eq(rawPlace(0),true);t.powerTick(375);t.death('Walter');eq(t.powerBusy(),false);t.powerTick(2000);eq(state().terminal.cells[0],null);eq(state().failed,true);t.restore();eq(state().terminal.found.length,9);eq(t.powerBusy(),false);go(...t.positions.relay);

// All 29 source references encountered through actual runtime requests; all four angles supported as projection only.
eq(t.powerTerminal(),true);eq(t.contactState().binding.clip,'R19_POWER_on');eq(t.skeletalSample(280).frame,7);eq(t.skeletalSample(420).frame,10);eq(t.skeletalSample(560).frame,14);t.powerTick(800);
eq(t.powerTerminal(),true);eq(t.contactState().binding.clip,'R19_POWER_off');eq(t.skeletalSample(560).frame,14);t.powerTick(800);eq(t.skeletalSample(0),null);
eq(t.selectToken(id0),true);
for(let i=0;i<9;i++){
 const prefix='R19_S'+String(i+1).padStart(2,'0');
 eq(rawPlace(i),true);eq(t.contactState().binding.clip,prefix+'_place');eq(t.contactState().binding.frames,37);eq(t.contactState().binding.travelM>.099,true);eq(t.skeletalSample(375).frame,10);eq(t.skeletalSample(1042).frame,26);eq(t.skeletalSample(1500).frame,37);eq(t.skeletalSample(500).coords.every(Number.isFinite),true);
 eq(t.contactSample(0).depth,1);eq(t.contactSample(700).depth>0&&t.contactSample(700).depth<1,true);eq(t.contactSample(1042).depth,0);eq(t.contactSample(1500).frame,37);t.powerTick(1500);
 eq(rawRotate(),true);eq(t.contactState().binding.clip,prefix+'_rotate');eq(t.skeletalSample(1042).frame,26);eq([0,375,700,1042,1500].some(ms=>Math.abs(t.skeletalSample(ms).postureOffsetDegrees)>0),true);eq(t.contactSample(375).angle,0);eq(t.contactSample(700).angle>0&&t.contactSample(700).angle<90,true);eq(t.contactSample(1042).angle,90);t.powerTick(1500);
 for(let j=1;j<=3;j++){eq(rawRotate(),true);eq(t.contactState().binding.mode,'technical-fallback');eq(t.skeletalSample(500),null);eq(t.contactSample(375).angle,j*90);eq(t.contactSample(1042).angle,(j+1)*90);t.powerTick(1500);}
 eq(state().terminal.turns[id0],0);eq(rawRemove(),true);eq(t.contactState().binding.clip,prefix+'_remove');eq(t.skeletalSample(458).frame,12);eq(t.skeletalSample(1125).frame,28);eq(t.contactSample(458).depth,0);eq(t.contactSample(1125).depth,1);t.powerTick(1500);eq(state().terminal.cells[i],null);
}
eq(rawRotate(),true);eq(t.contactState().binding.clip,null);t.powerTick(1500);
for(let j=0;j<3;j++)eq(t.rotateToken(),true);
eq(t.placeToken(0),true);eq(t.selectToken(id1),true);eq(t.placeToken(1),true);eq(rawPlace(0),true);eq(t.contactState().binding.clip,null);t.powerTick(1500);eq(state().terminal.cells[0],id1);eq(state().terminal.cells[1],id0);eq(t.removeToken(),true);eq(t.selectToken(id0),true);eq(t.removeToken(),true);
eq(t.contactSample(0),null);
for(let [i,[id,r]] of sol[0].entries())`);
// R22c checks use the real embedded renderMap against the inherited mock DOM.
replace("function finish(){", `eq(t.mapPresentation().regional,'hidden');eq(t.mapPresentation().artworkVisible,false);eq(nodes.get('objectiveArtwork').style.opacity,'0');nodes.get('atlasView').click();eq(t.mapPresentation().artworkVisible,true);eq(t.mapPresentation().clip,'none');nodes.get('playerView').click();eq(t.mapPresentation().artworkVisible,false);function finish(){`);
replace("eq(state().tag,true);eq(t.ringState(),'search');", `eq(state().tag,true);eq(t.ringState(),'search');eq(t.mapPresentation().local,'search');eq(nodes.get('ring').style.display,'block');let ring=[nodes.get('ring').style.left,nodes.get('ring').style.top,nodes.get('ring').style.width,nodes.get('ring').style.height];eq(t.mapPresentation().clip.startsWith('ellipse('),true);nodes.get('atlasView').click();eq(t.mapPresentation().clip,'none');eq(JSON.stringify([nodes.get('ring').style.left,nodes.get('ring').style.top,nodes.get('ring').style.width,nodes.get('ring').style.height]),JSON.stringify(ring));nodes.get('playerView').click();eq(t.mapPresentation().regional,'search');`);
replace("eq(state().farTag,true);", "eq(state().farTag,true);eq(t.mapPresentation().local,'terminal');eq(t.mapPresentation().regional,'search');");
replace("eq(state().failed,true);t.restore();eq(state().terminal.result,'off');", "eq(state().failed,true);eq(t.ringState(),'hidden');eq(t.mapPresentation().local,'hidden');t.restore();eq(t.ringState(),'search');eq(t.mapPresentation().local,'terminal');eq(state().terminal.result,'off');");
replace("eq(state().stage,'ack');eq(state().link,false);", "eq(state().stage,'ack');eq(state().link,false);eq(t.ringState(),'search');eq(t.mapPresentation().local,'terminal');");
replace("eq(state().terminal.ack,true);eq(t.ringState(),'hidden');", "eq(state().terminal.ack,true);eq(t.ringState(),'hidden');eq(t.mapPresentation().local,'hidden');eq(nodes.get('ring').style.display,'none');");
// R22e1: conditional campaign history and exact authored handoff.
replace("eq(state().stage,'talk')}", "eq(state().stage,'talk');finish()}");
replace("begin();go(-65.5,0);", `for(const prior of ['unknown','met','helped']){
 t.reset();eq(t.setEliHistory(prior),true);begin();eq(state().history.some(x=>x==='Eli: Jack?'),prior!=='unknown');eq(state().history.some(x=>x.includes('this is Eli')),prior==='unknown');eq(t.sceneLines('supplies').some(x=>x.includes('my mom was scared')),prior==='helped');eq(t.setEliHistory('unknown'),false);
}t.reset();t.action();finish();go(...t.positions.workerA);t.action();eq(state().dialogue.id,'workerBrief');finish();eq(state().workerBriefed,true);eq(state().committed,false);t.action();eq(state().dialogue,null);t.reset();eq(t.setEliHistory('bad'),false);let arc=require('../eli-arc/history.cjs'),prior=arc.initial();for(let e of ['meet','reachSafety','farewell','completeM7'])prior=arc.transition(prior,e);eq(arc.canFinishM7(prior),true);eq(t.setEliHistory(arc.historyForM19(JSON.parse(JSON.stringify(prior)))),true);begin();eq(state().history.includes('Eli: Jack?'),true);go(-65.5,0);`);
replace("finish();eq(state().carrier,true);eq(state().supply,true);t.action();eq(state().completed,false);", "finish();eq(state().carrier,false);eq(state().carrierJournal,null);eq(state().supply,true);t.death('Jack');t.restore();eq(state().carrier,false);t.action();eq(state().carrier,true);eq(state().carrierJournal.source,'Refuge');eq(state().carrierJournal.identifier,null);eq(state().history.at(-1),'Walter: Refuge found a match. One of the medical transports.');t.death('Jack');t.restore();eq(state().carrier,true);eq(state().dialogue.id,'farewell');eq(state().completed,false);");
// R22e2: both event orders, real position samples, no false confirmation/checkpoint or snap.
replace("for(let e of t.roster){go(e.x,e.y);t.action()}eq(state().stage,'after');eq(t.ringState(),'hidden');", `
function clearThreats(){for(let e of t.roster){go(e.x,e.y);t.action()}eq(state().enemy.some(Boolean),false)}
function restartWarning(){eq(state().stage,'warning');eq(state().watcher,true);eq(state().enemy.every(Boolean),true);eq(t.protectionStatus().ready,false);for(let i=0;i<6;i++)t.warnStep();t.encounterTick(60);eq(state().stage,'combat')}
function advanceShelter(){
 let prior=t.presenceState(),frames=0;
 for(;frames<1000&&!['Walter','Eli','Worker A','Worker B'].every(n=>t.protectionStatus()[n]);frames++){
  t.presenceTick(.05);let next=t.presenceState();
  for(let n of ['Walter','Eli','Worker A','Worker B']){
   let a=prior.actors[n].pos,b=next.actors[n].pos;
   eq(t.walkable(...b),true);eq(Math.hypot(a[0]-b[0],a[1]-b[1])<=.1050001,true,'no teleport '+n);
  }
  eq(next.resyncs,prior.resyncs,'no visual snap during evacuation');prior=next;
 }
 eq(frames>0&&frames<1000,true,'physical shelter arrival');return frames;
}
clearThreats();eq(state().stage,'combat');eq(t.protectionStatus().ready,false);eq(t.protectionStatus().threatsCleared,true);eq(t.protectionStatus()['Worker B'],true);eq(t.ringState(),'hidden');
go(...t.positions.shelter);t.action();eq(state().dialogue,null);eq(state().stage,'combat');eq(nodes.get('objective').textContent,'Protect Walter and Eli');eq(nodes.get('action').disabled,true);eq(t.view3DState().available,false);
let beforeWait=JSON.stringify(t.presenceState().actors);for(let i=0;i<10;i++)t.action();eq(JSON.stringify(t.presenceState().actors),beforeWait);eq(state().history.some(x=>x.includes('Access secured')),false);
t.death('Eli');eq(state().failed,true);t.presenceTick(.1);eq(t.protectionStatus().ready,false);t.restore();restartWarning();
clearThreats();go(-65.5,0);t.move(-1,0);eq(state().failed,true);t.restore();restartWarning();
let frames=advanceShelter();eq(state().stage,'combat');eq(t.protectionStatus().threatsCleared,false);eq(t.protectionStatus().ready,false);go(...t.positions.shelter);t.action();eq(state().dialogue,null);
t.death('Worker A');eq(state().failed,false);clearThreats();eq(state().stage,'after');eq(t.protectionStatus().ready,true);t.reset();begin();t.action();finish();restartWarning();
clearThreats();go(...t.positions.shelter);eq(state().stage,'combat');let fastFrames=advanceShelter();eq(frames,fastFrames);eq(state().stage,'after');eq(t.protectionStatus().ready,true);eq(nodes.get('action').disabled,false);eq(state().history.filter(x=>x.includes('Access secured')).length,1);eq(t.ringState(),'hidden');
let confirmed=t.presenceState();t.death('Jack');t.restore();eq(state().stage,'after');eq(state().enemy.some(Boolean),false);eq(state().watcher,false);eq(t.protectionStatus().ready,true);
for(let n of ['Walter','Eli','Worker A','Worker B'])eq(JSON.stringify(t.presenceState().actors[n].pos),JSON.stringify(confirmed.actors[n].pos));
let beforeDialogue=t.presenceState().resyncs;t.action();eq(state().dialogue.id,'postbattle');eq(t.presenceState().resyncs,beforeDialogue);finish();eq(state().stage,'tag');
// Re-enter original inherited walkthrough at C2 for unchanged downstream coverage.
t.death('Jack');t.restore();eq(state().stage,'after');
console.log('Shelter paths reached in '+fastFrames+' physical 50 ms steps; early-clear and arrival-first orders checked.');
`);
// R22f: physical return, range-aware dialogue, gesture gate, checkpoint and unknown solution.
replace("go(...t.positions.shelter);t.action();finish();eq(state().stage,'tag');go(...t.positions.walter);t.action();finish();eq(state().tag,true);", `
go(...t.positions.shelter);t.action();eq(state().dialogue.id,'postbattle');
let postIndex=state().dialogue.index;go(...t.positions.walter);t.action();eq(state().dialogue.index,postIndex);eq(nodes.get('action').disabled,true);
go(...t.positions.shelter);finish();eq(state().stage,'tag');eq(state().tag,false);eq(t.workshopStatus().ready,false);
go(...t.positions.walter);t.action();eq(state().dialogue,null);eq(nodes.get('action').disabled,true);eq(t.ringState(),'hidden');
t.death('Eli');t.restore();eq(state().stage,'after');eq(t.protectionStatus().ready,true);eq(state().cluePresented,false);
go(...t.positions.shelter);t.action();finish();go(...t.positions.walter);t.action();eq(state().dialogue,null);
let returnFrames=0,priorReturn=t.presenceState();
for(;returnFrames<1500&&!t.workshopStatus().ready;returnFrames++){
 t.presenceTick(.05);let next=t.presenceState();
 for(let n of ['Walter','Eli','Worker A','Worker B']){
  let a=priorReturn.actors[n].pos,b=next.actors[n].pos;
  eq(t.walkable(...b),true);eq(Math.hypot(a[0]-b[0],a[1]-b[1])<=.0625001,true,'no workshop teleport '+n);
 }
 eq(next.resyncs,priorReturn.resyncs,'no workshop snap');priorReturn=next;
}
eq(returnFrames>0&&returnFrames<1500,true);eq(nodes.get('action').disabled,false);
let resyncBefore=t.presenceState().resyncs;t.action();eq(state().dialogue.id,'bench');eq(t.presenceState().resyncs,resyncBefore);
t.action();eq(state().dialogue.index,1);eq(t.presenceState().actors.Eli.mode,'point');eq(t.clueProgress(),0);
for(let i=0;i<6;i++)t.action();eq(state().dialogue.index,1);eq(state().cluePresented,false);eq(state().tag,false);eq(state().terminal.found.length,0);
for(let i=0;i<4;i++)t.presenceTick(.05);eq(t.clueProgress()>0&&t.clueProgress()<1,true);
go(...t.positions.shelter);t.presenceTick(.05);eq(t.clueProgress(),0);t.action();eq(state().dialogue.index,1);
go(...t.positions.walter);for(let i=0;i<10;i++)t.presenceTick(.05);eq(t.clueProgress(),1);eq(t.presenceState().actors.Eli.mode,'point');eq(nodes.get('action').disabled,false);
t.action();eq(state().cluePresented,true);eq(state().tag,false);eq(t.ringState(),'hidden');finish();eq(state().tag,true);eq(state().terminal.found.length,0);eq(state().stage,'cross');
t.death('Walter');t.restore();eq(state().stage,'cross');eq(state().cluePresented,true);eq(state().tag,true);eq(state().terminal.found.length,0);
console.log('Workshop return completed in '+returnFrames+' measured 50 ms steps; clue posture, player range and saved handoff verified.');
`);
// R22h: timed pickups, world/inventory atomicity, input locks and failure recovery.
replace("for(let p of t.tokenProps.filter(p=>p.bank==='near').slice(0,3)){eq(t.walkable(...p.xy),true);go(...p.xy);eq(t.nearbyProp().id,p.id);t.action();let n=state().terminal.found.length;t.action();eq(state().terminal.found.length,n)}", `
function startPickup(p){go(...p.xy);eq(t.nearbyProp().id,p.id);let count=state().terminal.found.length;t.action();eq(t.powerBusy(),true);eq(t.contactState().kind,'pickup');eq(t.contactState().payload.id,p.id);eq(nodes.get('action').disabled,true);eq(state().terminal.found.length,count);return count}
function finishPickup(p,count){
 t.powerTick(279);eq(t.contactState().gripped,false);eq(state().terminal.found.length,count);
 t.powerTick(280);eq(t.contactState().gripped,true);eq(state().terminal.found.includes(p.id),false);
 let pos=JSON.stringify(state().pos);t.move(.15,0);eq(JSON.stringify(state().pos),pos);t.action();eq(t.contactState().payload.id,p.id);eq(t.powerTerminal(),false);eq(t.hint('normal'),null);
 t.powerTick(649);eq(state().terminal.found.length,count);t.powerTick(650);eq(state().terminal.found.length,count+1);eq(state().terminal.found.includes(p.id),true);eq(t.contactState().detent,true);
 t.powerTick(650);eq(state().terminal.found.length,count+1);t.powerTick(949);eq(t.powerBusy(),true);t.powerTick(950);eq(t.powerBusy(),false);eq(state().terminal.found.length,count+1);
}
let firstProp=t.tokenProps.find(p=>p.bank==='near'),firstCount=startPickup(firstProp);t.powerTick(280);t.death('Jack');eq(t.powerBusy(),false);t.powerTick(950);eq(state().terminal.found.length,firstCount);t.restore();eq(state().terminal.found.includes(firstProp.id),false);
for(let p of t.tokenProps.filter(p=>p.bank==='near').slice(0,3)){eq(t.walkable(...p.xy),true);let n=startPickup(p);finishPickup(p,n);t.action();eq(state().terminal.found.length,n+1);eq(t.powerBusy(),false)}
`);
replace("eq(t.powerBusy(),false);eq(completePower(),true);eq(state().terminal.result,'off');", `
eq(t.powerBusy(),false);let poweredProp=t.tokenProps.find(p=>!state().terminal.found.includes(p.id)&&p.bank==='far');go(...poweredProp.xy);let poweredCount=state().terminal.found.length;t.action();eq(t.powerBusy(),false);eq(state().terminal.found.length,poweredCount);eq(state().terminal.power,true);go(...t.positions.relay);eq(completePower(),true);eq(state().terminal.result,'off');
`);
replace("for(let p of t.tokenProps.filter(p=>!state().terminal.found.includes(p.id))){eq(t.walkable(...p.xy),true);go(...p.xy);eq(t.nearbyProp().id,p.id);t.action()}", `
let retryOnce=true;
for(let p of t.tokenProps.filter(p=>!state().terminal.found.includes(p.id))){eq(t.walkable(...p.xy),true);let n=startPickup(p);
 if(retryOnce){t.powerTick(650);eq(state().terminal.found.length,n+1);t.death('Walter');t.restore();eq(t.powerBusy(),false);eq(state().terminal.found.includes(p.id),true);eq(state().terminal.found.length,n+1);retryOnce=false;}
 else finishPickup(p,n);
}
eq(new Set(state().terminal.found).size,9);eq(state().history.filter(x=>x.startsWith('Recovered service token')).length,9);
`);

// R22l: reproduce the WebKit exact-boundary error with a fractional monotonic clock.
replace("const sandbox={document,window:{},performance:{now:()=>0}", "let testClock=0;const testMode=process.env.M19_HINT_MODE||'normal';const historySlots=new Map(),historyStorage={getItem:k=>historySlots.get(k)??null,setItem:(k,v)=>historySlots.set(k,v)};const sandbox={document,window:{sessionStorage:historyStorage},performance:{now:()=>testClock}");
replace("function finishPickup(p,count){","function finishPickup(p,count){const start=t.contactState().start;");
for(const n of [279,280,649,650,949,950]){
 // Only within finishPickup, not other zero-clock paths.
 const a=source.indexOf("function finishPickup("),b=source.indexOf("let firstProp=",a);
 source=source.slice(0,a)+source.slice(a,b).split("t.powerTick("+n+")").join("t.powerTick(start+"+n+")")+source.slice(b);
}
replace("let n=startPickup(p);finishPickup(p,n);t.action();","testClock=1000.1;eq((testClock+650)-testClock<650,true);let n=startPickup(p);finishPickup(p,n);testClock=0;t.action();");
// Select the rehearsal profile before the radio; the production campaign owns this choice.
replace("function begin(){t.action();","function begin(){eq(t.setHintMode(testMode),true);eq(nodes.get('difficulty').disabled,false);t.action();eq(t.setHintMode('bad'),false);eq(nodes.get('difficulty').disabled,true);");
replace("t.hint('normal'),null);\n t.powerTick(start+649)", "t.hint(testMode),null);\n t.powerTick(start+649)");
replace("go(...t.positions.relay);eq(t.hint('normal')!==null,true);eq(t.hint('normal')!==null,true);eq(t.hint('normal')!==null,true);eq(t.hint('normal'),null);", `
go(...t.positions.relay);eq(state().hintMode,testMode);eq(nodes.get('difficulty').disabled,true);
const wrongMode=testMode==='normal'?'difficult':'normal';eq(t.setHintMode(wrongMode),false);eq(t.hint(wrongMode),null);eq(state().terminal.hints,0);
nodes.get('difficulty').value=wrongMode;nodes.get('difficulty').onchange();eq(nodes.get('difficulty').value,testMode);
eq(t.selectToken(state().terminal.found[0]),true);eq(t.placeToken(0),true);
let arrangement=JSON.stringify(state().terminal.cells);nodes.get('boyHint').click();
eq(state().terminal.hints,1);eq(state().hintNotes.length,1);eq(JSON.stringify(state().terminal.cells),arrangement);eq(state().terminal.result,'off');let firstNote=state().hintNotes[0];
t.death('Jack');t.restore();eq(state().hintMode,testMode);eq(state().terminal.hints,1);eq(state().hintNotes[0],firstNote);eq(state().terminal.cells.every(x=>x===null),true);eq(state().terminal.found.length,9);
go(...t.positions.relay);const budget={normal:3,medium:2,difficult:1}[testMode];
for(let i=1;i<budget;i++){eq(t.hint(testMode)!==null,true);eq(state().terminal.hints,i+1)}
eq(t.hint(testMode),null);eq(nodes.get('boyHint').disabled,true);eq(state().hintNotes.length,budget);eq(nodes.get('hintText').textContent,state().hintNotes.join('\\n'));eq(state().terminal.cells.every(x=>x===null),true);
testClock=1000.1;const ts=testClock;eq(t.powerTerminal(),true);t.powerTick(ts+279);eq(t.contactState().gripped,false);t.powerTick(ts+280);eq(t.contactState().gripped,true);t.powerTick(ts+420);eq(t.contactState().throwing,true);t.powerTick(ts+559);eq(state().terminal.result,'off');t.powerTick(ts+560);eq(state().terminal.result,'red');eq(t.hint(testMode),null);t.powerTick(ts+800);eq(t.powerBusy(),false);testClock=0;eq(completePower(),true);eq(state().terminal.result,'off');
`);

// R22m: early-arrival blocking, actual NPC paths, and checkpoint-safe closing.
replace("go(...t.positions.plaque);eq(state().notice,true);t.action();finish();", `
function finishArrival(status,names){
 const before=t.presenceState().resyncs;let prior=t.presenceState(),frames=0;
 while(!status().ready&&frames++<1500){t.presenceTick(.05);const now=t.presenceState();for(let name of names){const p=prior.actors[name].pos,q=now.actors[name].pos;eq(t.walkable(...q),true);eq(Math.hypot(q[0]-p[0],q[1]-p[1])<=.0626,true)}prior=now;}
 eq(status().ready,true);eq(t.presenceState().resyncs,before);return frames;
}
go(...t.positions.plaque);eq(state().notice,true);eq(t.plaqueStatus().ready,false);eq(nodes.get('action').disabled,true);let resyncClosing=t.presenceState().resyncs;t.action();eq(state().dialogue,null);eq(state().farTag,false);
const plaqueFrames=finishArrival(t.plaqueStatus,['Worker B']);eq(nodes.get('action').disabled,false);t.action();eq(state().dialogue.id,'far');eq(t.presenceState().resyncs,resyncClosing);go(216,-11.2);let farIndex=state().dialogue.index;t.action();eq(state().dialogue.index,farIndex);go(...t.positions.plaque);finish();
`);
replace("eq(state().carrier,false);finish();eq(state().link,true);", `
eq(state().carrier,false);eq(t.relayStatus().ready,false);let ackIndex=state().dialogue.index;t.action();eq(state().dialogue.index,ackIndex);eq(state().link,false);
const relayFrames=finishArrival(t.relayStatus,['Worker B']);go(219,-11.2);t.action();eq(state().dialogue.index,ackIndex);go(...t.positions.relay);finish();eq(state().link,true);
`);
replace("t.death('Jack');t.restore();eq(state().link,true);eq(state().terminal.found.length,9);go(...t.positions.forecourt);t.action();", `
const departure=t.presenceState();t.death('Jack');t.restore();eq(state().link,true);eq(state().terminal.found.length,9);eq(t.forecourtStatus().ready,false);
for(const n of ['Walter','Eli','Worker A'])eq(JSON.stringify(t.presenceState().actors[n].pos),JSON.stringify(departure.actors[n].pos));go(...t.positions.forecourt);eq(t.forecourtStatus().ready,false);eq(nodes.get('action').disabled,true);t.action();eq(state().dialogue,null);eq(state().supply,false);
for(let i=0;i<10;i++)t.presenceTick(.05);eq(t.forecourtStatus().ready,false);t.death('Eli');t.restore();eq(state().link,true);eq(t.forecourtStatus().ready,false);eq(state().supply,false);go(...t.positions.forecourt);
const courtFrames=finishArrival(t.forecourtStatus,['Walter','Eli','Worker A']);eq(nodes.get('action').disabled,false);t.action();eq(state().dialogue.id,'supplies');eq(t.presenceState().resyncs,resyncClosing);
`);
replace("eq(state().dialogue.id,'farewell');eq(state().completed,false);finish();", `
eq(state().dialogue.id,'farewell');eq(state().completed,false);eq(t.forecourtStatus().ready,true);
while(state().dialogue&&state().line!=='Eli: You coming back?')t.action();
eq(state().line,'Eli: You coming back?');t.presenceTick(.05);eq(t.presenceState().jack.dialogueFocus,'Eli');t.action();eq(state().line,'Jack: I will.');t.presenceTick(.05);eq(t.presenceState().jack.dialogueFocus,'Eli');let farewellIndex=state().dialogue.index;go(-58,-15);t.action();eq(state().dialogue.index,farewellIndex);go(...t.positions.forecourt);finish();eq(t.presenceState().resyncs,resyncClosing);console.log('Closing arrival samples '+plaqueFrames+' plaque / '+relayFrames+' relay / '+courtFrames+' forecourt');
`);

 // R22n: the downstream record is committed exactly once at mission success.
replace("const grid=.25", "eq(t.handoff(),null);const grid=.25");
replace("eq(state().terminal.result,'green');", "eq(state().terminal.result,'green');eq(t.handoff(),null);");
replace("eq(state().terminal.ack,true);", "eq(state().terminal.ack,true);eq(t.handoff(),null);");
replace("eq(state().supply,true);", "eq(state().supply,true);eq(t.handoff(),null);");
replace("eq(state().dialogue.id,'farewell');eq(state().completed,false);", "eq(state().dialogue.id,'farewell');eq(state().completed,false);eq(t.handoff(),null);t.death('Jack');eq(t.handoff(),null);t.restore();eq(t.handoff(),null);eq(state().dialogue.id,'farewell');go(...t.positions.forecourt);");
replace("eq(state().completed,true);eq(state().committed,false);",`
eq(state().completed,true);eq(state().committed,false);const handoff=t.handoff();eq(handoff.schema,1);eq(handoff.completedMission,19);
eq(handoff.world.hawthorneDamCommunications,'both-banks-acknowledged');eq(handoff.world.supplies,'readiness-confirmed');eq(handoff.world.walter,'alive');eq(handoff.world.eli,'alive');
eq(handoff.next.objective,'Return to Refuge');eq(handoff.next.lead,'medical transport');eq(handoff.next.source,'Refuge');eq(handoff.next.identificationConfirmed,true);
for(let key of ['identifier','destination','schedule','facilityMarker'])eq(handoff.next[key],null);eq(handoff.next.actionableFamilyEvidence,false);
const serialized=JSON.stringify(handoff);handoff.next.destination='mutated copy';eq(JSON.stringify(t.handoff()),serialized);t.restore();eq(JSON.stringify(t.handoff()),serialized);t.action();eq(JSON.stringify(t.handoff()),serialized);
`);
replace("console.log('PASS '+checks", "eq(t.handoff().next.objective,'Return to Refuge');t.reset();eq(t.handoff(),null);console.log('PASS '+checks");


 // R22q: independent extraction of exact approved dialogue register rows.
replace("const grid=.25", `const approvedHintRows=fs.readFileSync(path.join(__dirname,'../dialogue_reconciled.csv'),'utf8').split(/\\r?\\n/).filter(line=>/^15[9],19,|^16[01],19,/.test(line));
const approvedHints=approvedHintRows.map(row=>row.match(/,"([^"]+)",Approved$/)[1]);eq(approvedHints.length,3);const hEngine=require('../m19-terminal/engine.js')(require('../m19-terminal/terminal.json')),hState=hEngine.fresh();for(let i=0;i<3;i++)eq(hEngine.hint(hState,'normal'),approvedHints[i]);const grid=.25`);
replace("eq(state().hintNotes.length,budget);", "eq(state().hintNotes.length,budget);eq(JSON.stringify(state().hintNotes),JSON.stringify(approvedHints.slice(0,budget)));");


 // R22r timed path, interruption replay, and no advancement during warning.
replace("t.action();finish();eq(state().stage,'warning');eq(t.encounterState().ground.length,3);",`
t.action();eq(state().stage,'talk');eq(state().dialogue.id,'inspection');t.action();eq(state().dialogue.index,1);
const originalInspection=t.sceneLines('inspection');const interruptedStart=state().dialogue.index;
t.encounterTick(4.5);eq(state().stage,'talk');eq(state().dialogue.id,'inspection');eq(state().encounterElapsed,null);
let beforeWarningMove=state().pos;t.move(.1,0);eq(state().pos.x>beforeWarningMove.x,true);
t.encounterTick(.5);eq(state().stage,'warning');eq(state().dialogue,null);eq(state().deferredInspection.reason,'elapsed');eq(state().deferredInspection.fromIndex,interruptedStart);eq(JSON.stringify(state().deferredInspection.lines),JSON.stringify(originalInspection.slice(interruptedStart)));eq(state().inspectionResumed,false);eq(state().encounterElapsed,0);
const savedDeferred=JSON.stringify(state().deferredInspection);let warningHistory=JSON.stringify(state().history);t.action();eq(JSON.stringify(state().history),warningHistory);
eq(t.encounterState().ground.length,3);`);
replace("eq(t.encounterState().elapsed,0);eq(state().watcher,true);", "eq(t.encounterState().elapsed,0);eq(JSON.stringify(state().deferredInspection),savedDeferred);eq(state().inspectionResumed,false);eq(state().watcher,true);");
replace("t.reset();begin();t.action();finish();restartWarning();", "t.reset();begin();t.action();t.action();t.encounterTick(5);eq(state().deferredInspection.reason,'elapsed');restartWarning();");
replace("go(...t.positions.shelter);finish();eq(state().stage,'tag');",`
go(...t.positions.shelter);const postLines=t.sceneLines('postbattle');eq(JSON.stringify(postLines.slice(8,8+originalInspection.length-interruptedStart)),JSON.stringify(originalInspection.slice(interruptedStart)));const preReplay=state().history.length;finish();eq(state().stage,'tag');eq(state().inspectionResumed,true);
for(let i=0;i<originalInspection.length;i++){const count=state().history.filter(x=>x===originalInspection[i]).length;eq(count,i===interruptedStart?2:1,'authored inspection line count '+i)}
eq(t.ringState(),'hidden');`);

// R22s: actual embedded M19 reader, not the test-only selection hook.
replace("eq(t.setEliHistory(arc.historyForM19(JSON.parse(JSON.stringify(prior)))),true);begin();eq(state().history.includes('Eli: Jack?'),true);", `
eq(arc.write(historyStorage,prior),true);
t.reset();eq(state().eliHistory,'helped');begin();eq(state().history.includes('Eli: Jack?'),true);
eq(t.sceneLines('supplies').some(x=>x.includes('my mom was scared')),true);
t.death('Eli');eq(state().failed,true);t.restore();eq(state().eliHistory,'helped');
historySlots.clear();t.reset();eq(state().eliHistory,'unknown');eq(t.sceneLines('supplies').some(x=>x.includes('my mom was scared')),false);
historyStorage.setItem(arc.storageKey,'{corrupt');t.reset();eq(state().eliHistory,'unknown');
let partial=arc.initial();for(let e of ['meet','reachSafety','farewell']){partial=arc.transition(partial,e);eq(arc.write(historyStorage,partial),true);t.reset();eq(state().eliHistory,'met');eq(t.sceneLines('supplies').some(x=>x.includes('my mom was scared')),false)}
historyStorage.setItem(arc.storageKey,JSON.stringify({...partial,met:false,completed:true}));t.reset();eq(state().eliHistory,'unknown');
historySlots.clear();t.reset();begin();
`);
// R24b: actual embedded campaign guidance and HUD follow the authored state.
replace("const grid=.25", `
const sequence=['M19-O01','M19-O02','M19-O03','M19-O04','M19-O05','M19-O06','M20-O01'];
function obj(id){
 const snapshot=JSON.stringify(state()),v=t.objectiveView();eq(v.main.id,id);eq(v.tracking,'main_pinned');
 eq(JSON.stringify(v.completed.map(x=>x.id)),JSON.stringify(sequence.slice(0,sequence.indexOf(id))));
 eq(nodes.get('objective').textContent,v.main.text);eq(JSON.stringify(state()),snapshot);return v;
}
obj('M19-O01');eq(t.objectiveView().target,null);const grid=.25`);
replace("const geom=require('../m19-physical/geometry.json');", `
t.action();finish();obj('M19-O02');eq(state().committed,false);go(-65.5,0);t.move(-1,0);eq(state().failed,false);obj('M19-O02');eq(t.objectiveView().navigation,'Walter');t.action();obj('M19-O02');nodes.get('atlasView').click();obj('M19-O02');nodes.get('playerView').click();obj('M19-O02');t.reset();obj('M19-O01');
const geom=require('../m19-physical/geometry.json');`);
replace("eq(state().stage,'talk');finish()}", "eq(state().stage,'talk');obj('M19-O03');finish();obj('M19-O03')}");
replace("eq(state().failed,true);t.restore();eq(state().stage,'talk');", "eq(state().failed,true);eq(t.objectiveView().failed,true);obj('M19-O03');eq(t.objectiveView().target,null);t.restore();eq(state().stage,'talk');obj('M19-O03');");
replace("eq(state().deferredInspection.reason,'elapsed');", "eq(state().deferredInspection.reason,'elapsed');obj('M19-O04');");
replace("eq(nodes.get('objective').textContent,'Protect Walter and Eli');", "eq(nodes.get('objective').textContent,'Protect Walter and Eli');obj('M19-O04');");
replace("eq(state().stage,'tag');eq(state().inspectionResumed,true);", "eq(state().stage,'tag');eq(state().inspectionResumed,true);obj('M19-O04');");
replace("eq(state().stage,'cross');", "eq(state().stage,'cross');obj('M19-O05');eq(t.objectiveView().target,null);eq(t.objectiveView().detail.includes('0/4'),true);");
replace("eq(state().farTag,true);eq(t.mapPresentation().local,'terminal');", "eq(state().farTag,true);eq(t.mapPresentation().local,'terminal');obj('M19-O05');eq(JSON.stringify(t.objectiveView().target),JSON.stringify(t.positions.relay));");
replace("eq(state().stage,'ack');eq(state().link,false);", "eq(state().stage,'ack');eq(state().link,false);obj('M19-O05');eq(t.objectiveView().detail.includes('two-way'),true);");
replace("eq(state().terminal.ack,true);", "eq(state().terminal.ack,true);obj('M19-O06');eq(t.objectiveView().navigation,'Near-bank forecourt');");
replace("eq(state().supply,true);eq(t.handoff(),null);", "eq(state().supply,true);eq(t.handoff(),null);obj('M19-O06');");
replace("const handoff=t.handoff();eq(handoff.schema,1);", "const handoff=t.handoff();obj('M20-O01');eq(t.objectiveView().navigation,'Refuge');eq(t.objectiveView().target,null);eq(handoff.schema,1);");
replace("t.restore();eq(JSON.stringify(t.handoff()),serialized);t.action();", "t.restore();eq(JSON.stringify(t.handoff()),serialized);obj('M20-O01');t.action();obj('M20-O01');");
// R27: exercise actual persistent checkpoint path in the existing full walkthrough.
replace("const sandbox={document,window:{sessionStorage:historyStorage},performance:", "let rejectDamWrites=false;const damSlots=new Map(),damStorage={getItem:k=>damSlots.get(k)??null,setItem:(k,v)=>{if(rejectDamWrites)throw Error('quota');damSlots.set(k,v)},removeItem:k=>damSlots.delete(k)};const sandbox={document,window:{sessionStorage:historyStorage,localStorage:damStorage},performance:");
replace("const state=t.state;", `function reopenDam(backing=damStorage){const localNodes=new Map(),doc={...document,getElementById:id=>{if(!localNodes.has(id))localNodes.set(id,node());return localNodes.get(id)}};const ctx={...sandbox,document:doc,window:{sessionStorage:historyStorage,localStorage:backing}};vm.runInNewContext(code,ctx);return ctx.window.m19test}
const state=t.state;`);
replace("nodes.get('atlasView').click();obj('M19-O02');", "eq(t.saveDamPosition(),true,nodes.get('damSaveStatus').textContent);eq(JSON.stringify(reopenDam().state().pos),JSON.stringify(state().pos));nodes.get('atlasView').click();obj('M19-O02');");
replace("eq(nodes.get('objective').textContent,v.main.text);", "eq(nodes.get('objective').textContent,v.main.text);const recorded=t.linkedState();eq(recorded?.objectives.active,id,nodes.get('damSaveStatus').textContent);");
replace("let arrangement=JSON.stringify(state().terminal.cells);nodes.get('boyHint').click();", `let arrangement=JSON.stringify(state().terminal.cells);
eq(t.saveDamPosition(),true,nodes.get('damSaveStatus').textContent);let reopened=reopenDam();eq(JSON.stringify(reopened.state().terminal.cells),arrangement);eq(JSON.stringify(reopened.state().pos),JSON.stringify(state().pos));eq(reopened.objectiveView().main.id,'M19-O05');eq(reopened.linkedState().retry.world.terminal.cells.every(x=>x===null),true);nodes.get('boyHint').click();`);
replace("eq(state().terminal.hints,1);eq(state().hintNotes[0],firstNote);", "eq(state().terminal.hints,1);eq(state().hintNotes[0],firstNote);eq(reopenDam().state().terminal.cells.every(x=>x===null),true);eq(reopenDam().state().terminal.hints,1);");
replace("obj('M20-O01');t.action();obj('M20-O01');", "obj('M20-O01');t.action();obj('M20-O01');const resumedDone=reopenDam();eq(resumedDone.state().completed,true);eq(JSON.stringify(resumedDone.handoff()),serialized);eq(resumedDone.objectiveView().main.id,'M20-O01');const damKey='dead-signal-m19-linked-v1:review',altSlots=new Map(damSlots),altStorage={getItem:k=>altSlots.get(k)??null,setItem:(k,v)=>{if(rejectDamWrites)throw Error('quota');altSlots.set(k,v)},removeItem:k=>altSlots.delete(k)};let damConfirmed=altSlots.get(damKey);const altDone=reopenDam(altStorage);rejectDamWrites=true;eq(altDone.saveDamPosition(),false);eq(altSlots.get(damKey),damConfirmed);rejectDamWrites=false;const stale=reopenDam(altStorage);eq(altDone.saveDamPosition(),true);eq(stale.saveDamPosition(),false);damConfirmed=altSlots.get(damKey);for(const mutate of [x=>x.resume.world.completed=false,x=>x.retry.world.terminal.found.pop(),x=>x.generation++,x=>{const o=JSON.parse(x.objectives);o.active='M19-O01';x.objectives=JSON.stringify(o)}]){const x=JSON.parse(damConfirmed);mutate(x);const bad=JSON.stringify(x);altSlots.set(damKey,bad);const recovered=reopenDam(altStorage);eq(recovered.state().stage,'home');eq(altSlots.get(damKey),bad)}altSlots.set(damKey,damConfirmed);");
// R28 receiver consumes the actual saved world and exact completed prefix, read-only.
replace("const state=t.state;", `const readEntry=require('../objectives/m20-entry.js'),routeData=require('../objectives/campaign.json').nodes.filter(n=>n.mission===19||n.id==='M20-O01').map(n=>({...n}));routeData[0].activationAfter=null;
const entryArgs={data:{nodes:routeData},terminalData:require('../m19-terminal/terminal.json'),geography:require('../ashford_geography.json')};
function receive(store=damStorage,args=entryArgs){return readEntry({...args,storage:store})}
const state=t.state;`);
replace("eq(recorded?.objectives.active,id,nodes.get('damSaveStatus').textContent);", "eq(recorded?.objectives.active,id,nodes.get('damSaveStatus').textContent);eq(receive().status,id==='M20-O01'?'ready':'blocked');eq(nodes.get('refugeContinuation').hidden,id!=='M20-O01');");
replace("const resumedDone=reopenDam();", String.raw`const entry=receive();eq(entry.status,'ready');eq(entry.active.id,'M20-O01');eq(entry.active.anchor,'Rail');eq(JSON.stringify(entry.marker.position),JSON.stringify(entryArgs.geography.coordinates.Refuge));eq(entry.completed.length,6);eq(entry.arrivalConfirmed,false);eq(entry.world.hawthorneDamCommunications,'both-banks-acknowledged');eq(entry.world.supplies,'readiness-confirmed');eq(entry.evidence.identifier,null);eq(entry.evidence.destination,null);eq(entry.evidence.schedule,null);eq(entry.evidence.facilityMarker,null);eq(entry.evidence.actionableFamilyEvidence,false);
const actualRecord=damSlots.get('dead-signal-m19-linked-v1:review');eq(JSON.stringify(receive()),JSON.stringify(entry));eq(damSlots.get('dead-signal-m19-linked-v1:review'),actualRecord);
for(const mutate of [x=>x.resume.world.handoff.next.destination='invented',x=>x.retry.world.terminal.ack=false,x=>x.resume.world.handoff.next.actionableFamilyEvidence=true,x=>x.retry.world.protected.Eli=false,x=>x.resume.world.terminal.cells.reverse(),x=>{const o=JSON.parse(x.objectives);o.completed.pop();x.objectives=JSON.stringify(o)}]){const x=JSON.parse(actualRecord);mutate(x);const bad=JSON.stringify(x),nonwrite={getItem:()=>bad,setItem:()=>{throw Error('must not write')}};eq(receive(nonwrite).status,'blocked')}
eq(receive({getItem:()=>null}).status,'blocked');const brokenGeo=JSON.parse(JSON.stringify(entryArgs.geography));brokenGeo.coordinates.Refuge[0]++;eq(receive(damStorage,{...entryArgs,geography:brokenGeo}).status,'blocked');
const receiverFile=path.join(__dirname,'../m20-entry/index.html'),receiverHTML=fs.readFileSync(receiverFile,'utf8'),receiverNodes=new Map(),receiverNode=()=>({...node(),hidden:false}),receiverDoc={...document,getElementById:id=>{if(!receiverNodes.has(id))receiverNodes.set(id,receiverNode());return receiverNodes.get(id)}};
let receiverTimer=null;const receiverContext=vm.createContext({document:receiverDoc,window:{localStorage:damStorage},JSON,Math,Object,setTimeout:fn=>{receiverTimer=fn;return 1},clearTimeout:()=>{receiverTimer=null}});for(const match of receiverHTML.matchAll(/<script(?: src="([^"]+)")?>([\s\S]*?)<\/script>/g)){vm.runInContext(match[1]?fs.readFileSync(path.resolve(path.dirname(receiverFile),match[1]),'utf8'):match[2],receiverContext)}
eq(receiverNodes.get('objective').textContent,'Return to Refuge');eq(receiverNodes.get('ready').hidden,false);eq(receiverNodes.get('blocked').hidden,true);const left=receiverNodes.get('pin').style.left,top=receiverNodes.get('pin').style.top;receiverNodes.get('atlasMap').click();eq(receiverNodes.get('pin').style.left,left);eq(receiverNodes.get('pin').style.top,top);eq(damSlots.get('dead-signal-m19-linked-v1:review'),actualRecord);
const travelKey='dead-signal-m20-travel-v1:review',sourceKey='dead-signal-m19-linked-v1:review',snapshot=()=>vm.runInContext('travel.snapshot()',receiverContext);
eq(snapshot().step,0);eq(JSON.stringify(snapshot().position),JSON.stringify(entryArgs.geography.coordinates['Hawthorne Dam']));eq(damSlots.has(travelKey),false);eq(receiverNodes.get('investigation').hidden,true);
for(let i=1;i<=32;i++){receiverNodes.get('travelForward').click();eq(snapshot().step,i);eq(snapshot().arrived,i===32);eq(snapshot().completed.length,i===32?7:6)}
eq(JSON.stringify(snapshot().position),JSON.stringify(entryArgs.geography.coordinates.Refuge));eq(receiverNodes.get('investigation').hidden,false);eq(receiverNodes.get('objective').textContent,'Corroborate the medical transport lead');eq(receiverNodes.get('recordGap').disabled,true);
receiverNodes.get('refugeReport').click();eq(receiverNodes.get('recordGap').disabled,true);receiverNodes.get('ethanNote').click();eq(receiverNodes.get('recordGap').disabled,false);receiverNodes.get('recordGap').click();eq(snapshot().recordedGap,true);eq(snapshot().evidence.identifier,null);eq(snapshot().evidence.destination,null);eq(snapshot().evidence.actionableFamilyEvidence,false);eq(damSlots.get(sourceKey),actualRecord);
eq(receiverNodes.get('identityPuzzle').hidden,false);eq(snapshot().identification.matched,false);eq(snapshot().identification.attempts,0);
function choosePair(t,i){receiverNodes.get('transferRecord').value=t;receiverNodes.get('inspectionRecord').value=i;receiverNodes.get('verifyIdentity').click()}
choosePair('T1','I1');eq(snapshot().identification.result,'seal-mismatch');eq(snapshot().identification.matched,false);eq(snapshot().evidence.identifier,null);
choosePair('T3','I2');eq(snapshot().identification.result,'trace-mismatch');choosePair('T2','I4');eq(snapshot().identification.result,'plate-mismatch');choosePair('T2','I3');eq(snapshot().identification.matched,true);eq(snapshot().identification.attempts,4);eq(snapshot().identification.fixturePlate,'MED-B-3472');eq(snapshot().active.text,'Establish the transport recovery opportunity');eq(snapshot().evidence.identifier,null);eq(snapshot().evidence.destination,null);eq(snapshot().evidence.facilityMarker,null);eq(snapshot().evidence.actionableFamilyEvidence,false);eq(snapshot().completed.length,7);eq(receiverNodes.get('recoveryNext').hidden,false);eq(receiverNodes.get('verifyIdentity').disabled,true);eq(damSlots.get(sourceKey),actualRecord);
eq(receiverNodes.get('localRecovery').hidden,false);eq(snapshot().recovery.step,0);eq(snapshot().recovery.videoPlayed,false);
const expectedEvents=['review-opportunity','approach-plate','check-plate','approach-seal','check-seal','approach-cab','enter-cab','drive-gate','drive-lane','drive-pad','park','exit-cab','approach-interface','connect-recorder','test-interface'];let recoveryReject=false;try{vm.runInContext("travel.advanceRecovery('test-interface')",receiverContext)}catch{recoveryReject=true}eq(recoveryReject,true);
for(let i=0;i<expectedEvents.length;i++){eq(snapshot().recovery.event,expectedEvents[i]);receiverNodes.get('recoveryAction').click();eq(snapshot().recovery.step,i+1);eq(snapshot().recovery.playbackReady,i===expectedEvents.length-1);eq(snapshot().recovery.videoPlayed,false);eq(snapshot().evidence.identifier,null);eq(snapshot().evidence.actionableFamilyEvidence,false);if(i===6){eq(receiverNodes.get('travelBack').disabled,true);let r=false;try{vm.runInContext('travel.move(-1)',receiverContext)}catch{r=true}eq(r,true)}}
eq(receiverNodes.get('playbackReady').hidden,false);eq(receiverNodes.get('recoveryAction').disabled,true);eq(snapshot().active.text,'Playback ready · encounter staging pending');eq(snapshot().completed.length,7);eq(damSlots.get(sourceKey),actualRecord);
eq(receiverNodes.get('encounterPanel').hidden,false);eq(snapshot().encounter.phase,'idle');eq(snapshot().encounter.clue,false);eq(snapshot().destination.label,'Refuge');
receiverNodes.get('fightStart').click();eq(snapshot().encounter.phase,'battle');eq(snapshot().encounter.hostileObserved,true);eq(snapshot().encounter.gateOpen,false);eq(receiverNodes.get('travelBack').disabled,true);eq(receiverNodes.get('recordingPanel').hidden,true);
let fightRejected=false;try{vm.runInContext("travel.advanceEncounter('skip-recording')",receiverContext)}catch{fightRejected=true}eq(fightRejected,true);
receiverNodes.get('fightPersonnel').click();eq(snapshot().encounter.personnel,1);receiverNodes.get('fightCover').click();receiverNodes.get('fightPersonnel').click();eq(snapshot().encounter.phase,'battle');receiverNodes.get('fightCover').click();receiverNodes.get('fightMachine').click();eq(snapshot().encounter.phase,'playback');eq(snapshot().encounter.health,3);eq(snapshot().encounter.reversed,true);eq(snapshot().encounter.designatedDown,true);eq(snapshot().encounter.attackerFailed,true);eq(snapshot().encounter.knownSabotageCause,false);eq(snapshot().encounter.gateOpen,false);eq(receiverNodes.get('recordingPanel').hidden,false);eq(snapshot().encounter.clue,false);eq(snapshot().evidence.actionableFamilyEvidence,false);
eq(typeof receiverTimer,'function');receiverTimer();eq(snapshot().encounter.recordingIndex,1);eq(snapshot().encounter.gateOpen,false);receiverNodes.get('recordingSkip').click();eq(receiverTimer,null);eq(snapshot().encounter.phase,'reflection');eq(snapshot().encounter.clue,true);eq(snapshot().encounter.gateOpen,false);eq(snapshot().encounter.facility,null);eq(snapshot().encounter.liveContact,false);
receiverNodes.get('reflectionNext').click();eq(snapshot().encounter.phase,'breaker');eq(snapshot().encounter.gateOpen,false);receiverNodes.get('breakerClear').click();eq(snapshot().encounter.phase,'responder');eq(snapshot().encounter.gateOpen,true);eq(receiverNodes.get('travelBack').disabled,true);receiverNodes.get('responderAid').click();eq(snapshot().encounter.complete,true);eq(snapshot().active.anchor,'Home');eq(snapshot().destination.label,'Mercer residence');eq(JSON.stringify(snapshot().destination.position),JSON.stringify(entryArgs.geography.coordinates['Mercer residence']));eq(snapshot().evidence.facilityMarker,null);eq(snapshot().evidence.actionableFamilyEvidence,false);eq(snapshot().completed.length,7);eq(damSlots.get(sourceKey),actualRecord);
eq(snapshot().wall.step,0);eq(snapshot().mission21Preview,false);eq(receiverNodes.get('evidenceWall').hidden,true);
let wallRejected=false;try{vm.runInContext("travel.wallAction('freight','freight-b')",receiverContext)}catch{wallRejected=true}eq(wallRejected,true);
const preWall=damSlots.get(travelKey);for(let i=1;i<=24;i++){receiverNodes.get('homeForward').click();eq(snapshot().wall.step,i);eq(snapshot().mission21Preview,false);eq(snapshot().destination.label,'Mercer residence')}
eq(snapshot().wall.atHome,true);eq(receiverNodes.get('evidenceWall').hidden,false);eq(receiverNodes.get('jackDeduction').textContent.includes('marking'),true);
let motionFrame=null;receiverContext.window.requestAnimationFrame=fn=>{motionFrame=fn};receiverNodes.get('freightA').click();eq(snapshot().wall.feedback,null);eq(receiverNodes.get('freightB').disabled,true);eq(receiverNodes.get('homeBack').disabled,true);motionFrame(0);motionFrame(700);eq(snapshot().wall.feedback,null);motionFrame(1400);eq(snapshot().wall.phase,'freight');eq(receiverNodes.get('jackDeduction').textContent,'Jack: No, I don’t think that’s right.');eq(receiverNodes.get('freightB').disabled,false);delete receiverContext.window.requestAnimationFrame;receiverNodes.get('freightA').click();eq(receiverNodes.get('jackDeduction').textContent,'Jack: No… that mark is different.');receiverNodes.get('freightB').click();eq(snapshot().wall.phase,'align');receiverNodes.get('surveyRegistration').value='switch';receiverNodes.get('surveyRegistration').onchange();receiverNodes.get('compareSurvey').click();eq(snapshot().wall.feedback,'alignment-mismatch');eq(snapshot().wall.jackLine.includes('doesn’t line up'),true);receiverNodes.get('rotateRight').click();receiverNodes.get('surveyRegistration').value='bridge';receiverNodes.get('surveyRegistration').onchange();receiverNodes.get('compareSurvey').click();eq(snapshot().wall.phase,'trace');receiverNodes.get('branchA').click();eq(snapshot().wall.feedback,'branch-mismatch');eq(snapshot().mission21Preview,false);receiverNodes.get('branchB').click();eq(snapshot().mission21Preview,true);eq(snapshot().destination.label,'Helix');eq(snapshot().active.anchor,'Lab');eq(JSON.stringify(snapshot().destination.position),JSON.stringify(entryArgs.geography.localCoordinates.Lab.coordinates));eq(snapshot().evidence.facilityMarker,null);eq(snapshot().evidence.actionableFamilyEvidence,false);eq(receiverNodes.get('homeBack').disabled,true);eq(damSlots.get(sourceKey),actualRecord);
const motion=require('../objectives/m20-wall-motion.js'),plans=[['freight','freight-a'],['freight','freight-b'],['rotate',-1],['rotate',1],['register','bridge'],['compare'],['trace','B']];
for(const a of plans){const seq=motion.plan(...a);eq(seq.frames[0].name,'rest');eq(seq.frames.at(-1).name,'rest');eq(motion.sample(seq,seq.duration).done,true);eq(motion.sample(seq,0).done,false);for(let i=1;i<seq.frames.length;i++){const prev=seq.frames[i-1],f=seq.frames[i];if(!f.board){eq(f.support,true);eq(f.pinch,true);eq(f.tack,'held')}if(prev.tack==='seated'&&f.tack==='held'){eq(prev.pinch,true);eq(prev.support,true)}if(prev.tack==='held'&&f.tack==='seated'){eq(prev.board,true);eq(prev.pinch,true)}if(prev.pinch&&!f.pinch)eq(f.tack,'seated')}for(let ms=0;ms<seq.duration;ms+=10){const frame=motion.sample(seq,ms);if(!frame.board){eq(frame.support,true);eq(frame.pinch,true);eq(frame.tack,'held')}if(frame.paper[1]>0)eq(frame.board,false)}}
eq(motion.plan('rotate',-1).frames.at(-1).paper[2],-90);eq(motion.plan('rotate',1).frames.at(-1).paper[2],90);mustReject(()=>motion.plan('rotate',2));eq(motion.reaction({feedback:'mark-mismatch'},0).line,'No, I don’t think that’s right.');eq(motion.reaction({feedback:'mark-mismatch'},1).line!=='No, I don’t think that’s right.',true);eq(motion.reaction({feedback:'solved',jackLine:'That’s where it leads.'}).emotion,'Relief and resolve');eq(receiverNodes.get('wallMotion').hidden,false);
const travelFactory=require('../objectives/m20-travel.js'),travelReload=travelFactory({...entryArgs,storage:damStorage});eq(JSON.stringify(travelReload.snapshot()),JSON.stringify(snapshot()));mustReject(()=>travelReload.move(-1));mustReject(()=>travelReload.moveHome(-1));const backSlots=new Map([[sourceKey,actualRecord],[travelKey,preWall]]),backStore={getItem:k=>backSlots.get(k)??null,setItem:(k,v)=>backSlots.set(k,v)};const back=travelFactory({...entryArgs,storage:backStore});back.move(-1);eq(back.snapshot().arrived,true);eq(back.snapshot().atRefuge,false);mustReject(()=>back.review('refuge-report'));back.move(1);eq(back.snapshot().recordedGap,true);eq(travelReload.snapshot().recordedGap,true);eq(travelReload.snapshot().identification.matched,true);eq(travelReload.snapshot().identification.attempts,4);eq(travelReload.snapshot().recovery.ready,true);eq(travelReload.snapshot().recovery.videoPlayed,false);eq(travelReload.snapshot().encounter.complete,true);eq(travelReload.snapshot().encounter.clue,true);
const isolatedSlots=new Map([[sourceKey,actualRecord]]),isolated={getItem:k=>isolatedSlots.get(k)??null,setItem:(k,v)=>isolatedSlots.set(k,v),removeItem:k=>isolatedSlots.delete(k)};const one=travelFactory({...entryArgs,storage:isolated}),two=travelFactory({...entryArgs,storage:isolated});function mustReject(fn){let r=false;try{fn()}catch{r=true}eq(r,true)}mustReject(()=>one.moveHome(1));mustReject(()=>one.wallAction('freight','freight-b'));mustReject(()=>one.advanceEncounter('start'));mustReject(()=>one.advanceRecovery('review-opportunity'));mustReject(()=>one.submitIdentification('T2','I3'));mustReject(()=>one.review('refuge-report'));mustReject(()=>one.recordGap());mustReject(()=>one.move(2));one.move(1);mustReject(()=>two.move(1));const originalWrite=isolated.setItem;isolated.setItem=()=>{throw Error('quota')};mustReject(()=>one.move(1));eq(one.snapshot().step,1);isolated.setItem=originalWrite;one.reset();eq(one.snapshot().step,0);eq(isolatedSlots.get(sourceKey),actualRecord);isolatedSlots.set(travelKey,'corrupt');const corrupt=travelFactory({...entryArgs,storage:isolated});mustReject(()=>corrupt.snapshot());eq(corrupt.reset().step,0);isolatedSlots.delete(sourceKey);mustReject(()=>corrupt.move(1));mustReject(()=>travelFactory({...entryArgs,storage:isolated}));
const identityEngine=require('../objectives/m20-identification.js'),identityRecords=identityEngine.records(),matches=[];for(const t of identityRecords.transfers)for(const i of identityRecords.inspections)if(identityEngine.classify(t.id,i.id)==='match')matches.push([t.id,i.id]);eq(JSON.stringify(matches),JSON.stringify([['T2','I3']]));mustReject(()=>identityEngine.submit(identityEngine.initial(),'T1','invalid'));mustReject(()=>identityEngine.validate({...identityEngine.initial(),result:'match'}));
const older=JSON.parse(damSlots.get(travelKey));delete older.identification;delete older.recovery;delete older.encounter;delete older.wall;delete older.homeIdentity;const migratedSlots=new Map([[sourceKey,actualRecord],[travelKey,JSON.stringify(older)]]),migratedStore={getItem:k=>migratedSlots.get(k)??null,setItem:(k,v)=>migratedSlots.set(k,v),removeItem:k=>migratedSlots.delete(k)};const migrated=travelFactory({...entryArgs,storage:migratedStore});eq(migrated.snapshot().recordedGap,true);eq(migrated.snapshot().identification.matched,false);eq(migrated.snapshot().identification.attempts,0);migrated.submitIdentification('T2','I3');eq(migrated.snapshot().identification.matched,true);eq(migrated.snapshot().recovery.step,0);eq(migrated.snapshot().evidence.identifier,null);const falsified=JSON.parse(migratedSlots.get(travelKey));falsified.identification.inspection='I4';migratedSlots.set(travelKey,JSON.stringify(falsified));const invalidIdentity=travelFactory({...entryArgs,storage:migratedStore});mustReject(()=>invalidIdentity.snapshot());eq(invalidIdentity.reset().identification.matched,false);eq(migratedSlots.get(sourceKey),actualRecord);
const recoveryEngine=require('../objectives/m20-recovery.js'),lay=recoveryEngine.layout();let rs=recoveryEngine.initial();const inside=(p,r)=>p[0]>=r[0]&&p[0]<=r[2]&&p[1]>=r[1]&&p[1]<=r[3];for(let i=0;i<lay.drive.length-1;i++){const p=lay.drive[i],q=lay.drive[i+1];for(let j=0;j<=100;j++){const x=p[0]+(q[0]-p[0])*j/100,y=p[1]+(q[1]-p[1])*j/100;for(const dx of [-lay.vehicleSize[0]/2,lay.vehicleSize[0]/2])for(const dy of [-lay.vehicleSize[1]/2,lay.vehicleSize[1]/2])eq(inside([x+dx,y+dy],lay.lane),true)}}for(const event of expectedEvents){mustReject(()=>recoveryEngine.advance(rs,'invalid-event'));rs=recoveryEngine.advance(rs,event)}eq(recoveryEngine.view(rs).ready,true);mustReject(()=>recoveryEngine.advance(rs,'test-interface'));mustReject(()=>recoveryEngine.validate({version:rs.version,history:['test-interface']}));eq(recoveryEngine.view(rs).productionLocation,null);
const encounterEngine=require('../objectives/m20-encounter.js');let e=encounterEngine.initial();mustReject(()=>encounterEngine.advance(e,'advance-recording'));e=encounterEngine.advance(e,'start');for(let i=0;i<5;i++)e=encounterEngine.advance(e,'hold');eq(encounterEngine.view(e).phase,'failed');mustReject(()=>encounterEngine.advance(e,'skip-recording'));e=encounterEngine.advance(e,'retry');eq(encounterEngine.view(e).health,3);eq(encounterEngine.view(e).personnel,2);eq(encounterEngine.view(e).ordinary,1);e=encounterEngine.advance(e,'hinder-attacker');eq(encounterEngine.view(e).attackerFailed,false);mustReject(()=>encounterEngine.advance(e,'hinder-attacker'));for(const action of ['relocate','resolve-personnel','relocate','resolve-personnel','resolve-ordinary'])e=encounterEngine.advance(e,action);eq(encounterEngine.view(e).phase,'playback');mustReject(()=>encounterEngine.advance(e,'breaker-clear'));for(let i=0;i<3;i++)e=encounterEngine.advance(e,'advance-recording');eq(encounterEngine.view(e).clue,true);eq(encounterEngine.view(e).phase,'reflection');eq(encounterEngine.view(e).gateOpen,false);mustReject(()=>encounterEngine.validate({version:e.version,history:['start','skip-recording']}));for(const action of ['reflect','breaker-clear','responder-aid'])e=encounterEngine.advance(e,action);eq(encounterEngine.view(e).complete,true);mustReject(()=>encounterEngine.advance(e,'retry'));eq(encounterEngine.view(e).facility,null);
const resumedDone=reopenDam();`);
const file=path.join(__dirname,'test.cjs'),m=new Module(file,module);m.filename=file;m.paths=module.paths;m._compile(source,file);
