from pathlib import Path
from hashlib import sha256
import json
root=Path(__file__).parent
base=root.parent/'m19-map/index.html'
assert sha256(base.read_bytes()).hexdigest()=='c5a2008bf51fe6495d7be098677acec11bbc99e0add771da1e04ded5df930c06'
s=base.read_text()
def change(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
change('carrier:false,completed:false','carrier:false,carrierJournal:null,eliHistory:"unknown",workerBriefed:false,completed:false')
recognition=["Eli: Jack?","Jack: Look at you.","Eli: I was eight when we met.","Jack: I remember.","Eli: Walter's been showing me how all this works.","Jack: He's a pretty good teacher.","Walter: Don't tell him that.","Eli: Too late."]
extra={
'recognized':recognition,
'introduction':["Walter: Jack, this is Eli. He's been helping me out.","Eli: Walter's been showing me how all this works.","Jack: He's a pretty good teacher.","Walter: Don't tell him that.","Eli: Too late."],
'workerBrief':["Worker A: They don't know we've got it ready. We don't know if they can take it.","Jack: How long's it been like this?","Worker A: Long enough that nobody wants to promise anything anymore."],
'inspection':["Walter: We kept the water moving. Never got the two banks talking again.","Jack: So the dam still works?","Walter: Parts of it. Keeping it running and getting people working together are two different problems.","Jack: What do you need?","Walter: A way for both sides to hear each other. Then we can start fixing the rest.","Jack: I remember seeing the smoke from Brookhaven.","Walter: The dam stayed up. We kept the local systems going. Everything else was a patch job.","Jack: And if we reconnect it, the Ascended can use it too.","Walter: Could. So can everyone waiting on those supplies.","Jack: Then let's make it work."]}
change('const objectives=', 'Object.assign(scenes,'+json.dumps(extra)+');\nconst objectives=')
change("function beginDialogue(id,next){s.dialogue={id,index:0,next};say(scenes[id][0])}", """function sceneLines(id){if(id==='supplies'&&s.eliHistory==='helped')return [scenes.supplies[0],"Eli: When we met, my mom was scared. I was too.","Eli: I never said thank you.","Jack: You were eight. You didn't have to.","Eli: I know. I just wanted to.",...scenes.supplies.slice(2)];return scenes[id]}
function setEliHistory(v){if(s.committed||!['home','travel'].includes(s.stage)||!['helped','met','unknown'].includes(v))return false;s.eliHistory=v;return true}
function beginDialogue(id,next){s.dialogue={id,index:0,next};say(sceneLines(id)[0]);if(id==='farewell'){s.carrier=true;s.carrierJournal={source:'Refuge',status:'authored carrier reference received',identifier:null,destination:null};save()}}""")
change("if(d.index+1<scenes[d.id].length){d.index++;say(scenes[d.id][d.index]);return} s.dialogue=null;s.stage=d.next;", "const lines=sceneLines(d.id);if(d.index+1<lines.length){d.index++;say(lines[d.index]);return} if(d.id==='farewell'&&!(s.link&&s.supply&&s.carrier&&Object.values(s.protected).every(Boolean)))return;s.dialogue=null;s.stage=d.next;")
change("if(d.id==='supplies'){s.supply=true;s.carrier=true;save()}", "if(d.id==='workerBrief'){s.workerBriefed=true}if(['recognized','introduction'].includes(d.id))save();if(d.id==='inspection'){s.warningIndex=0;s.encounterElapsed=0;save();timer=0}if(d.id==='supplies'){s.supply=true;save()}")
change("case'travel':if(near(spots.walter)){s.committed=true;s.stage='talk';say('Walter: We kept the water moving. Never got the two banks talking again.');save()}break;", "case'travel':if(near(spots.walter)){s.committed=true;s.stage='talk';beginDialogue(s.eliHistory==='unknown'?'introduction':'recognized','talk');save()}else if(!s.workerBriefed&&near(spots.workerA)){beginDialogue('workerBrief','travel')}break;")
change("case'talk':if(near(spots.walter)){say('Jack: And if we reconnect it, the Ascended can use it too. Walter: Could. So can everyone waiting on those supplies.');s.stage='warning';s.warningIndex=0;s.encounterElapsed=0;save();timer=0}break;", "case'talk':if(near(spots.walter)){beginDialogue('inspection','warning')}break;")
change("s.link&&s.supply&&s.carrier&&Object.values(s.protected).every(Boolean)){beginDialogue('farewell','done')", "s.link&&s.supply&&Object.values(s.protected).every(Boolean)){beginDialogue('farewell','done')")
change("+'/5.';$('notes')", "+'/5.';if(s.carrierJournal)$('journal').textContent+=' · Refuge reported a carrier match; identifier and destination not specified in this prototype.';$('notes')")
change("window.m19test={state:", "window.m19test={setEliHistory,sceneLines:id=>copy(sceneLines(id)),state:")
# Descriptive terminology: transport vehicle distinct from onboard recorder.
change("Walter: Refuge has a match. A carrier ID.", "Walter: Refuge found a match. One of the medical transports.")
change("Jack: They know where it's going?", "Jack: Do they know where it's headed?")
change("Walter: Not yet. They've got the number. They want to talk to you.", "Walter: Not yet. They've confirmed the vehicle's identification. They want to talk to you.")
change("Confirm the carrier lead and say goodbye", "Confirm the medical transport lead and say goodbye")
change("Mission complete · Follow the carrier lead", "Mission complete · Follow the medical transport lead")
change("Mission complete — return to Refuge and follow the carrier lead.", "Mission complete — return to Refuge and follow the medical transport lead.")
change("authored carrier reference received", "authored medical transport reference received")
change("Refuge reported a carrier match; identifier and destination not specified in this prototype.", "Refuge identified a medical transport vehicle; identification number and destination not specified in this prototype.")

# R22e2: protection safety is driven by actual authored actor arrival, not dialogue snapping.
change("// R20 render-only presentation, no authoring of new canonical locations or gameplay state.", "// R22e2: existing collision-checked actor paths; arrival is authoritative for the protection gate.")
change("let required=id==='postbattle'?['Walter','Eli','Worker A']:id==='bench'?", "let required=id==='bench'?")
change("function snapshot(){return JSON.parse(JSON.stringify({actors,jack,time,resyncs}))}\n return {reset,tick,snapshot,paths}", """function shelterStatus(){
  const arrived=(name,goal,roomId)=>{
   const c=actors[name],room=g.rooms.find(r=>r.id===roomId);
   if(!c||!room||!goal)return false;
   const [x,y]=c.pos,[x0,y0,x1,y1]=room.rect;
   return c.index>=c.route.length&&c.delay<=0&&dist(c.pos,goal)<=.02&&x>=x0&&x<=x1&&y>=y0&&y<=y1&&walkable(x,y);
  };
  const status={Walter:arrived('Walter',shelter.Walter,'E2'),Eli:arrived('Eli',shelter.Eli,'E2'),'Worker A':arrived('Worker A',shelter['Worker A'],'E2'),'Worker B':arrived('Worker B',wB.home,'DV')};
  return {...status,ready:Object.values(status).every(Boolean)};
 }
 function snapshot(){return JSON.parse(JSON.stringify({actors,jack,time,resyncs}))}
 return {reset,tick,snapshot,paths,shelterStatus}""")
change("function action(){if(powerBusy()", """function protectionStatus(){
 const people=presence.shelterStatus(),threatsCleared=!s.enemy.some(Boolean),survivors=Object.values(s.protected).every(Boolean);
 return {...people,threatsCleared,survivors,ready:people.ready&&threatsCleared&&survivors&&!s.failed};
}
function settleProtection(){
 if(s.stage!=='combat'||!protectionStatus().ready)return false;
 s.stage='after';say('Access secured. Walter, Eli and worker A are sheltered.');save();return true;
}
function advancePresence(dt){
 presence.tick(s,dt,powerBusy());
 if(settleProtection())update();
}
function action(){if(powerBusy()""")
change("if(!s.enemy.some(Boolean)&&Object.values(s.protected).every(Boolean)){s.stage='after';say('Access secured. Walter, Eli and worker A are sheltered.');save()}", "if(!s.enemy.some(Boolean)&&!settleProtection()){say('Ground threats cleared. Confirming everyone has reached shelter.')}")
change("case'after':if(near(spots.shelter)){beginDialogue('postbattle','tag')}", "case'after':if(protectionStatus().ready&&near(spots.shelter)){beginDialogue('postbattle','tag')}")
change("combat:'Resolve nearby machine',after:", "combat:s.enemy.some(Boolean)?'Resolve nearby machine':'Shelter evacuation in progress',after:")
change("presence.tick(s,dt/1000,powerBusy());zoneAudio.tick", "advancePresence(dt/1000);zoneAudio.tick")
change("presenceTick:dt=>presence.tick(s,dt,powerBusy()),presenceMix:", "presenceTick:advancePresence,protectionStatus,presenceMix:")

change("s.stage==='warning'||s.stage==='puzzle'&&!t&&!s.dialogue", "s.stage==='warning'||s.stage==='combat'&&!s.enemy.some(Boolean)||s.stage==='puzzle'&&!t&&!s.dialogue")
change("s.stage==='warning'||s.stage==='puzzle'&&!nearbyProp()&&!s.dialogue", "s.stage==='warning'||s.stage==='combat'&&!s.enemy.some(Boolean)||s.stage==='puzzle'&&!nearbyProp()&&!s.dialogue")

# R22f: physical workshop return and supervised clue gesture; existing text and anchors.
change("resyncs=0;\n function target", "resyncs=0,pointProgress=0;\n function target")
change("resyncs=0;\n  actors=", "resyncs=0;pointProgress=0;\n  actors=")
change("let required=id==='bench'?['Walter','Eli']:id==='far'||id==='ack'?", "let required=id==='far'||id==='ack'?")
change("const speaking=speaker(s);\n  for(let c", """const speaking=speaker(s);
  const pointing=s.stage==='tag'&&s.dialogue?.id==='bench'&&s.dialogue.index===1&&dist([s.pos.x,s.pos.y],a.workshop_bench)<=2;
  pointProgress=pointing?Math.min(.45,pointProgress+dt):0;
  for(let c""")
change("if((talk||listen)&&c.speed===0)c.heading=Math.atan2(s.pos.y-c.pos[1],s.pos.x-c.pos[0]);", """if((talk||listen)&&c.speed===0){
    const focus=listen&&actors[speaking]&&dist(c.pos,actors[speaking].pos)<3?actors[speaking].pos:[s.pos.x,s.pos.y];
    c.heading=Math.atan2(focus[1]-c.pos[1],focus[0]-c.pos[0]);
   }""")
change("c.gesture=talk?.5+.5*Math.sin(time*4+c.phase):0;", """c.gesture=talk?.5+.5*Math.sin(time*4+c.phase):0;
   if(pointing&&c.name==='Eli'&&c.speed===0){c.mode='point';c.heading=Math.atan2(a.workshop_bench[1]-c.pos[1],a.workshop_bench[0]-c.pos[0]);c.gesture=pointProgress/.45;}""")
change("function shelterStatus(){\n  const arrived=", "const arrived=")
change("  const status={Walter:arrived('Walter',shelter.Walter", " function shelterStatus(){\n  const status={Walter:arrived('Walter',shelter.Walter")
change("return {reset,tick,snapshot,paths,shelterStatus}", """function workshopStatus(){
  const status={Walter:arrived('Walter',workshop.Walter,'B'),Eli:arrived('Eli',workshop.Eli,'B'),'Worker A':arrived('Worker A',a.worker_A,'A')};
  return {...status,ready:status.Walter&&status.Eli};
 }
 return {reset,tick,snapshot,paths,shelterStatus,workshopStatus,clueProgress:()=>pointProgress/.45}""")
change("ctx.moveTo(0,4);ctx.lineTo(4+gesture-stretch,7);", "ctx.moveTo(0,4);if(c.mode==='point'){let reach=reduce?1:c.gesture;ctx.lineTo(4+7*reach,7*(1-reach));}else ctx.lineTo(4+gesture-stretch,7);")
change("tag:false,farTag:false", "tag:false,cluePresented:false,farTag:false")
change("if(s.repair)updateInteraction();if(postbattle", "if(s.repair||['after','tag'].includes(s.stage))updateInteraction();if(postbattle")
change("function advanceDialogue(){const d=s.dialogue; if(!d)return;", """function sceneActionBlocked(){
 if(s.stage==='after')return !near(spots.shelter);
 if(s.stage==='tag')return !near(spots.walter)||!presence.workshopStatus().ready||(s.dialogue?.id==='bench'&&s.dialogue.index===1&&presence.clueProgress()<1);
 return false;
}
function sceneActionLabel(){
 if(s.stage==='tag'){
  if(!presence.workshopStatus().ready)return 'Walter and Eli are returning to the workshop';
  if(!near(spots.walter))return 'Return to Walter and Eli';
  if(s.dialogue?.id==='bench'&&s.dialogue.index===1&&presence.clueProgress()<1)return 'Eli is showing the station tag';
 }
 if(s.stage==='after'&&!near(spots.shelter))return 'Return to the shelter';
 return null;
}
function advanceDialogue(){const d=s.dialogue; if(!d||sceneActionBlocked())return;
 if(d.id==='bench'&&d.index===1)s.cluePresented=true;""")
change("if(d.id==='bench'){s.tag=true;", "if(d.id==='bench'){if(!s.cluePresented)throw Error('BANK A clue not presented');s.tag=true;")
change("presence.tick(s,dt,powerBusy());\n if(settleProtection())update();", "let blocked=sceneActionBlocked();presence.tick(s,dt,powerBusy());\n if(settleProtection()||blocked!==sceneActionBlocked())update();")
change("function action(){if(powerBusy()||s.failed||s.completed)return;", "function action(){if(powerBusy()||s.failed||s.completed||sceneActionBlocked())return;")
change("case'tag':if(near(spots.walter)){beginDialogue('bench','cross')}", "case'tag':if(near(spots.walter)&&presence.workshopStatus().ready){beginDialogue('bench','cross')}")
change("near(spots.relay,13)].join('|')", "near(spots.relay,13),sceneActionBlocked(),sceneActionLabel()].join('|')")
change("s.stage==='combat'&&!s.enemy.some(Boolean)||s.stage==='puzzle'&&!t&&!s.dialogue", "s.stage==='combat'&&!s.enemy.some(Boolean)||sceneActionBlocked()||s.stage==='puzzle'&&!t&&!s.dialogue")
change("s.stage==='combat'&&!s.enemy.some(Boolean)||s.stage==='puzzle'&&!nearbyProp()&&!s.dialogue", "s.stage==='combat'&&!s.enemy.some(Boolean)||sceneActionBlocked()||s.stage==='puzzle'&&!nearbyProp()&&!s.dialogue")
change("$('action').textContent=s.dialogue?'Continue dialogue':t?", "$('action').textContent=sceneActionLabel()||(s.dialogue?'Continue dialogue':t?")
change("s.stage==='puzzle'?'Search nearby props':$('action').textContent}", "s.stage==='puzzle'?'Search nearby props':s.stage==='tag'?'Read tag with Eli':s.stage==='after'?'Speak at shelter':$('action').textContent)}")
change("$('action').textContent=s.dialogue?'Continue dialogue':({home:", "$('action').textContent=sceneActionLabel()||(s.dialogue?'Continue dialogue':({home:")
change("[s.stage]||'Interact';lastInteraction=", "[s.stage]||'Interact');lastInteraction=")
change("presenceTick:advancePresence,protectionStatus,presenceMix:", "presenceTick:advancePresence,protectionStatus,workshopStatus:presence.workshopStatus,clueProgress:presence.clueProgress,presenceMix:")


# R22h: contextual pickup using the existing contact scheduler. No new token/prop coordinates.
change("const contactTiming={place:", "const contactTiming={pickup:{grip:280,commit:650,end:950},place:")
change("function contactAllowed(kind,p){\n if(!canOperate()", """function contactAllowed(kind,p){
 if(kind==='pickup'){
  const t=tokenProps.find(t=>t.id===p.id);
  return !!t&&canSearch()&&!s.terminal.power&&!s.terminal.ack&&!s.terminal.found.includes(t.id)&&near(t.xy,12);
 }
 if(!canOperate()""")
change("if(m.kind==='place')ok=te.place", "if(m.kind==='pickup')ok=te.find(s.terminal,p.id);\n  if(m.kind==='place')ok=te.place")
change("m.detent=true;sfx.cue(m.kind==='power'?'switch':'seat');", """m.detent=true;sfx.cue(m.kind==='pickup'?'pickup':m.kind==='power'?'switch':'seat');
  if(m.kind==='pickup'){const t=tokenProps.find(t=>t.id===p.id);say('Recovered service token from '+t.name+'.');save()}""")
change("if(!te.find(s.terminal,t.id))return false;say('Recovered service token from '+t.name+'.');sfx.cue('pickup');save();return true", "if(!startContact('pickup',{id:t.id}))return false;say('Inspecting '+t.name+'.');return true")
change("({place:'Positioning token…',", "({pickup:'Recovering token…',place:'Positioning token…',")
change("function updateInteraction(){let t=nearbyProp(),key=", """function pickupLabel(){return powerMotion?.kind==='pickup'?'Recovering token…':null}
function updateInteraction(){let t=nearbyProp(),key=""")
change("sceneActionBlocked(),sceneActionLabel()].join('|')", "sceneActionBlocked(),sceneActionLabel(),pickupLabel()].join('|')")
change("sceneActionBlocked()||s.stage==='puzzle'&&!t&&!s.dialogue", "sceneActionBlocked()||!!pickupLabel()||s.stage==='puzzle'&&!t&&!s.dialogue")
change("sceneActionBlocked()||s.stage==='puzzle'&&!nearbyProp()&&!s.dialogue", "sceneActionBlocked()||!!pickupLabel()||s.stage==='puzzle'&&!nearbyProp()&&!s.dialogue")
change("$('action').textContent=sceneActionLabel()||(s.dialogue?'Continue dialogue':t?", "$('action').textContent=pickupLabel()||sceneActionLabel()||(s.dialogue?'Continue dialogue':t?")
change("$('action').textContent=sceneActionLabel()||(s.dialogue?'Continue dialogue':({home:", "$('action').textContent=pickupLabel()||sceneActionLabel()||(s.dialogue?'Continue dialogue':({home:")
change("function paint(){", """// Local prop silhouettes only; no remote token pins or new physical footprint.
function drawSearchProp(ctx,px,py,t){
 const x=px(t.xy[0]),y=py(t.xy[1]),n=t.name.toLowerCase();
 if(x<0||x>900||y<0||y>465)return;
 ctx.save();ctx.translate(x,y);ctx.lineWidth=1;ctx.strokeStyle='#aaa79a';ctx.fillStyle='#505750';
 if(n.includes('tin')){ctx.beginPath();ctx.ellipse(0,0,6,4,0,0,Math.PI*2);ctx.fill();ctx.stroke()}
 else if(n.includes('pouch')){ctx.beginPath();ctx.ellipse(0,0,6,4,.2,0,Math.PI*2);ctx.fill();ctx.stroke();ctx.beginPath();ctx.moveTo(-4,0);ctx.lineTo(4,0);ctx.stroke()}
 else {ctx.fillRect(-7,-4,14,8);ctx.strokeRect(-7,-4,14,8);ctx.beginPath();ctx.moveTo(-3,0);ctx.lineTo(3,0);ctx.stroke()}
 const active=powerMotion?.kind==='pickup'&&powerMotion.payload.id===t.id;
 if(active&&powerMotion.gripped&&!powerMotion.detent){ctx.fillStyle='#bcb9aa';ctx.strokeStyle='#65665d';ctx.beginPath();ctx.arc(0,0,3,0,Math.PI*2);ctx.fill();ctx.stroke()}
 else if(canSearch()&&!s.terminal.found.includes(t.id)&&near(t.xy,12)){ctx.strokeStyle='#d1c3a5';ctx.strokeRect(-9,-6,18,12)}
 ctx.restore();
}
function paint(){""")
change("if(canSearch())for(let t of tokenProps)if(!s.terminal.found.includes(t.id)&&near(t.xy,35))mark(t.xy,'#b8b0a1','');", "for(let t of tokenProps)if(near(t.xy,35))drawSearchProp(ctx,px,py,t);")
change("const jackVisual={...motion.jack,pos:[s.pos.x,s.pos.y],name:'Jack'};", """const jackVisual={...motion.jack,pos:[s.pos.x,s.pos.y],name:'Jack'};
 if(powerMotion?.kind==='pickup'){
  const p=tokenProps.find(t=>t.id===powerMotion.payload.id),dx=p.xy[0]-s.pos.x,dy=p.xy[1]-s.pos.y;
  if(Math.hypot(dx,dy)>.01)jackVisual.heading=Math.atan2(dy,dx);
  jackVisual.mode='pickup';jackVisual.gesture=powerMotion.gripped&&!powerMotion.detent?1:0;
 }""")
change("if(c.mode==='point'){let reach=reduce?1:c.gesture;", "if(c.mode==='point'||c.mode==='pickup'){let reach=reduce?1:c.gesture;")


# R22i: bind verified contact source references; project rigid fixture, not skin.
clips=json.loads((root.parent/'m19-terminal-motion/clips.json').read_text())
verified=json.loads((root.parent/'m19-terminal-motion/saved-verification.json').read_text())
change("const contactTiming=", (root/'contact-projection.js').read_text()+"\nconst contactProjection=createContactProjection("+json.dumps(clips,separators=(',',':'))+","+json.dumps(verified,separators=(',',':'))+");\nconst contactTiming=")
change("target:!s.terminal.power,gripped:false", "target:!s.terminal.power,binding:contactProjection.bind(kind,payload,s.terminal),gripped:false")
change("if(elapsed>=t.end){powerMotion=null;update()}","if(elapsed>=t.end){powerMotion=null;update()}else paintContact(elapsed)")
change("function renderTerminal(){let show=", """let contactCoin=null;
function paintContact(elapsed){
 const m=powerMotion;if(!m||!contactCoin)return;
 const v=contactProjection.sample(m,contactTiming[m.kind],elapsed);
 const reduced=typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches;
 contactCoin.style.opacity=m.kind==='place'&&!m.gripped||m.kind==='remove'&&m.detent?'0':'1';
 contactCoin.style.transform='translateY('+((reduced?0:v.depth)*-24)+'%) scale('+(1+(reduced?0:v.depth)*.18)+') rotate('+((reduced?m.binding.turn*90:v.angle))+'deg)';
}
function renderTerminal(){contactCoin=null;let show=""")
change("if(id)b.append(coin(id));else b.textContent='·';b.onclick", """const m=powerMotion,active=m&&!m.detent&&m.payload.slot===i&&['place','rotate','remove'].includes(m.kind);
 if(active&&m.kind==='place'&&!id&&m.binding.old<0){contactCoin=coin(m.payload.id);contactCoin.className+=' contact-projection';b.append(contactCoin)}
 else if(id){const d=coin(id);b.append(d);if(active&&m.kind!=='place'){contactCoin=d;d.className+=' contact-projection'}}
 else b.textContent='·';b.onclick""")
change("return b}));\n$('tokenRack')","return b}));\nif(powerMotion)paintContact(Math.max(0,powerMotion.last-powerMotion.start));\n$('tokenRack')")
change(".coin span{position:absolute}", ".contact-projection{border-radius:50%;background:radial-gradient(circle at 30% 30%,#c0c3b6,#747e75 52%,#a4a99d 75%,#3d4840);color:#121b15;pointer-events:none}.coin span{position:absolute}")
change("contactState:()=>powerMotion?copy(powerMotion):null,", "contactState:()=>powerMotion?copy(powerMotion):null,contactSample:ms=>powerMotion?contactProjection.sample(powerMotion,contactTiming[powerMotion.kind],ms):null,")

# Distinguish the existing opt-in synthesized mechanical detents.
change("m.kind==='power'?'switch':'seat'", "m.kind==='power'?'switch':m.kind==='rotate'?'turn':m.kind==='remove'?'withdraw':'seat'")
change("(kind==='seat'?720:245)", "({seat:720,turn:470,withdraw:340,switch:245,pickup:245}[kind]||245)")

# R22j: actual captured joint samples; scheduler drives frame selection, never semantic state.
samples=json.loads((root/'skeletal-samples.json').read_text())
posture=json.loads((root/'posture-refinement.json').read_text())
change("const contactTiming=", (root/'skeletal-player.js').read_text()+"\nconst skeletalPlayer=createSkeletalPlayer("+json.dumps(samples,separators=(',',':'))+","+json.dumps({"clips":{k:{"offsetDegrees":v["offsetDegrees"]} for k,v in posture["clips"].items()}},separators=(',',':'))+");\nconst contactTiming=")
change('<p id="terminalFeedback" role="status">', '<canvas id="skeletalReference" width="520" height="245" style="display:none;width:100%;height:auto;border:1px solid #35463d;margin-top:8px" aria-label="Technical body and hand reference from existing recorded skeletal motion"></canvas><p id="terminalFeedback" role="status">')
change("else paintContact(elapsed)", "else {paintContact(elapsed);paintSkeletal(elapsed)}")
change("function renderTerminal(){contactCoin=null;", """function skeletalSample(elapsed){
 if(!powerMotion)return null;
 return skeletalPlayer.sample(powerMotion,contactTiming[powerMotion.kind],elapsed);
}
function paintSkeletal(elapsed){
 const canvas=$('skeletalReference'),disabled=typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches;
 const sample=disabled?null:skeletalSample(elapsed);
 canvas.style.display=sample?'block':'none';
 if(sample){const ctx=canvas.getContext('2d');if(ctx)skeletalPlayer.draw(ctx,sample,skeletalSample(0));}
}
function renderTerminal(){contactCoin=null;paintSkeletal(powerMotion?Math.max(0,powerMotion.last-powerMotion.start):0);""")
change("contactSample:ms=>powerMotion?", "skeletalSample,contactSample:ms=>powerMotion?")


# R22l: exact absolute contact deadlines (fractional monotonic clock safe).
change("if(elapsed>=t.grip&&!m.gripped)", "if(now>=m.start+t.grip&&!m.gripped)")
change("elapsed>=t.throwing&&!m.throwing", "now>=m.start+t.throwing&&!m.throwing")
change("if(elapsed>=t.commit&&!m.detent)", "if(now>=m.start+t.commit&&!m.detent)")
change("if(elapsed>=t.end){powerMotion=null;update()}", "if(now>=m.start+t.end){powerMotion=null;update()}")

# R22l: campaign difficulty rehearsed before the radio call, never a mid-puzzle toggle.
change('hintMode:"normal"}}','hintMode:"normal",hintNotes:[]}}')
change('<section id="notes"><label>Hint difficulty <select id="difficulty"><option value="normal">Normal</option><option value="medium">Medium</option><option value="difficult">Difficult</option></select></label><button id="boyHint">Read Eli’s notes</button>', '<label id="hintSetup">Mission rehearsal difficulty <select id="difficulty"><option value="normal">Normal</option><option value="medium">Medium</option><option value="difficult">Difficult</option></select></label><section id="notes"><p id="hintBudget"></p><button id="boyHint">Read Eli’s notes</button>')
change("function readHint(mode){return !powerBusy()&&canSearch()&&!s.terminal.power?te.hint(s.terminal,mode):null}", """const hintLimits=Object.freeze({normal:3,medium:2,difficult:1});
function setHintMode(mode){
 if(s.stage!=='home'||s.dialogue||!Object.hasOwn(hintLimits,mode))return false;
 s.hintMode=mode;renderHints();return true;
}
function hintAvailable(){return !powerBusy()&&canSearch()&&!s.terminal.power&&s.terminal.hints<hintLimits[s.hintMode]}
function renderHints(){
 const setup=s.stage==='home'&&!s.dialogue;
 $('hintSetup').style.display=setup?'block':'none';$('difficulty').disabled=!setup;$('difficulty').value=s.hintMode;
 $('notes').style.display=canSearch()?'block':'none';
 $('boyHint').disabled=!hintAvailable();
 $('hintBudget').textContent=s.hintMode[0].toUpperCase()+s.hintMode.slice(1)+' · '+(hintLimits[s.hintMode]-s.terminal.hints)+' optional notes remaining';
 $('hintText').style.whiteSpace='pre-line';$('hintText').textContent=s.hintNotes.join(String.fromCharCode(10));
}
function readHint(mode=s.hintMode){
 if(mode!==s.hintMode||!hintAvailable())return null;
 const note=te.hint(s.terminal,s.hintMode);
 if(note===null)return null;
 s.hintNotes.push(note);
 // Preserve discovered knowledge only; do not save unsolved token arrangement, power or player position.
 if(checkpoint){checkpoint.terminal.hints=s.terminal.hints;checkpoint.hintNotes=copy(s.hintNotes)}
 renderHints();return note;
}""")
change("function renderTerminal(){contactCoin=null;paintSkeletal", "function renderTerminal(){contactCoin=null;renderHints();paintSkeletal")
change("$('notes').style.display=canSearch()?'block':'none';if(!s.terminal.hints){$('hintText').textContent='';$('difficulty').value=s.hintMode}renderTerminal();", "renderTerminal();")
change("$('difficulty').onchange=()=>{if(s.terminal.hints===0)s.hintMode=$('difficulty').value;else $('difficulty').value=s.hintMode};$('boyHint').onclick=()=>{$('hintText').textContent=readHint(s.hintMode)||'No further notes. Follow the engraved connection.';};", "$('difficulty').onchange=()=>{setHintMode($('difficulty').value);renderHints()};$('boyHint').onclick=()=>{readHint();renderHints()};")
change("window.m19test={setEliHistory,", "window.m19test={setEliHistory,setHintMode,")


# R22m: physical presence at the closing scenes; no new locations, story or dialogue.
change("""  let required=id==='far'||id==='ack'?['Worker B']:['supplies','farewell'].includes(id)?['Walter','Eli','Worker A']:[];
  for(let name of required){let c=actors[name];if(dist(c.pos,c.goal)>.02){c.pos=[...c.goal];c.route=[];c.index=0;c.speed=0;resyncs++}}""",
 """  // Scene transitions no longer teleport participants; action gates wait for local arrival.""")
change("function snapshot(){return JSON.parse(JSON.stringify({actors,jack,time,resyncs}))}", """function snapshot(){return JSON.parse(JSON.stringify({actors,jack,time,resyncs,stage,scene,pointProgress}))}
 function restoreSnapshot(saved,s){
  if(!saved){reset(s);return;}
  const p=JSON.parse(JSON.stringify(saved));actors=p.actors;jack=p.jack;time=p.time;resyncs=p.resyncs;stage=p.stage;scene=p.scene;pointProgress=p.pointProgress;lastJack=[s.pos.x,s.pos.y];
 }
 function plaqueStatus(){return {ready:arrived('Worker B',wB.plaque,'D')}}
 function relayStatus(){return {ready:arrived('Worker B',wB.relay,'D')}}
 function forecourtStatus(){
  const status={Walter:arrived('Walter',forecourt.Walter,'A'),Eli:arrived('Eli',forecourt.Eli,'A'),'Worker A':arrived('Worker A',forecourt['Worker A'],'A')};
  return {...status,ready:Object.values(status).every(Boolean)};
 }""")
change("return {reset,tick,snapshot,paths,shelterStatus,workshopStatus,clueProgress:", "return {reset,tick,snapshot,restoreSnapshot,paths,shelterStatus,workshopStatus,plaqueStatus,relayStatus,forecourtStatus,clueProgress:")
change("let s=reset(), checkpoint=null, speech=false", "let s=reset(), checkpoint=null,checkpointPresence=null, speech=false")
change("function save(){checkpoint=copy(s)}","function save(){checkpoint=copy(s);checkpointPresence=presence.snapshot()}")
change("s=copy(checkpoint);presence.reset(s);","s=copy(checkpoint);if(['cross','puzzle','ack','return','farewell','done'].includes(s.stage))presence.restoreSnapshot(checkpointPresence,s);else presence.reset(s);")
change("view3D=false;checkpoint=null;timer=0;","view3D=false;checkpoint=null;checkpointPresence=null;timer=0;")
change("if(s.repair||['after','tag'].includes(s.stage))updateInteraction();","if(s.repair||['after','tag','return','farewell'].includes(s.stage))updateInteraction();")
change("if(s.stage==='after')return !near(spots.shelter);", """if(s.stage==='after')return !near(spots.shelter);
 if(s.stage==='cross'&&s.dialogue?.id==='far')return !near(spots.plaque,13)||!presence.plaqueStatus().ready;
 if(s.stage==='cross'&&near(spots.plaque,13)&&!nearbyProp())return !presence.plaqueStatus().ready;
 if(s.stage==='ack')return !near(spots.relay,13)||!presence.relayStatus().ready;
 if(['return','farewell'].includes(s.stage))return !near(spots.forecourt)||!presence.forecourtStatus().ready;""")
change("if(s.stage==='after'&&!near(spots.shelter))return 'Return to the shelter';", """if(s.stage==='after'&&!near(spots.shelter))return 'Return to the shelter';
 if(s.stage==='cross'&&s.dialogue?.id==='far'&&!near(spots.plaque,13))return 'Return to the relay plaque';
 if(s.stage==='cross'&&near(spots.plaque,13)&&!nearbyProp()&&!presence.plaqueStatus().ready)return 'Worker B is approaching the plaque';
 if(s.stage==='ack'&&!near(spots.relay,13))return 'Return to the relay';
 if(s.stage==='ack'&&!presence.relayStatus().ready)return 'Worker B is approaching the relay';
 if(['return','farewell'].includes(s.stage)&&!near(spots.forecourt))return 'Return to the near-bank forecourt';
 if(['return','farewell'].includes(s.stage)&&!presence.forecourtStatus().ready)return 'Walter, Eli and the worker are gathering';""")
change("case'cross':if(near(spots.plaque,13)){", "case'cross':if(near(spots.plaque,13)&&presence.plaqueStatus().ready){")
change("s.stage==='after'?'Speak at shelter':$('action').textContent", "s.stage==='after'?'Speak at shelter':s.stage==='return'?'Confirm supplies':s.stage==='farewell'?'Say goodbye':$('action').textContent")
change("workshopStatus:presence.workshopStatus,clueProgress:", "workshopStatus:presence.workshopStatus,plaqueStatus:presence.plaqueStatus,relayStatus:presence.relayStatus,forecourtStatus:presence.forecourtStatus,clueProgress:")
# Local closing dialogue facing cues; radio speakers remain at their own bank.
change("jack.mode=contact?'interact':jack.weight>.10?'walk':s.dialogue?'listen':'idle';", """jack.mode=contact?'interact':jack.weight>.10?'walk':s.dialogue?'listen':'idle';
  jack.dialogueFocus=null;
  if(!contact&&s.dialogue&&['far','ack','supplies','farewell'].includes(s.dialogue.id)&&jack.weight<=.10){
   const lines=sceneLines(s.dialogue.id);
   let focus=speaking;
   if(focus==='Jack'){for(let i=s.dialogue.index-1;i>=0;i--){const m=lines[i].match(/^(Walter|Eli|Worker A|Worker B):/);if(m){focus=m[1];break}}}
   const c=actors[focus];
   if(c&&dist(c.pos,j)<3&&!/[(](?:local link test|restored test link|link test)[)]/.test(s.line||'')){jack.dialogueFocus=focus;jack.heading=Math.atan2(c.pos[1]-j[1],c.pos[0]-j[0]);}
  }""")


# R22n: commit a narrowly scoped handoff only after the entire farewell.
change("carrierJournal:null,eliHistory:", "carrierJournal:null,handoff:null,eliHistory:")
change("function advanceDialogue(){", """function closingHandoff(){
 if(!s.completed||s.stage!=='done'||s.failed||s.committed||s.dialogue||!s.link||s.localTest||!s.supply||!s.carrier||!s.carrierJournal||s.carrierJournal.source!=='Refuge'||!s.terminal.ack||!s.terminal.power||s.terminal.result!=='green'||!te.valid(s.terminal)||!Object.values(s.protected).every(Boolean))return null;
 return {schema:1,completedMission:19,world:{hawthorneDamCommunications:'both-banks-acknowledged',supplies:'readiness-confirmed',walter:'alive',eli:'alive'},next:{objective:'Return to Refuge',lead:'medical transport',source:'Refuge',identificationConfirmed:true,identifier:null,destination:null,schedule:null,facilityMarker:null,actionableFamilyEvidence:false}};
}
function advanceDialogue(){""")
change("s.completed=true;s.committed=false;say('Mission complete — return to Refuge and follow the medical transport lead.');save()", "s.completed=true;s.committed=false;s.handoff=closingHandoff();if(!s.handoff)throw Error('Invalid M19 completion handoff');say('Mission complete — return to Refuge and follow the medical transport lead.');save()")
change("renderTerminal();renderMap();$('retry')", "if(s.handoff)$('journal').textContent+=' · Both banks acknowledged; supply readiness confirmed. Return to Refuge to corroborate the medical transport lead. No destination confirmed.';renderTerminal();renderMap();$('retry')")
change("state:()=>copy(s),move,action", "state:()=>copy(s),handoff:()=>copy(s.handoff),move,action")


# R22o: reuse the existing floor/rig for the optional forecourt rehearsal.
change('"3D safe-room view";','(s.stage===\'after\'? "3D safe-room view":"3D forecourt view");')
change('aria-label="3D technical postbattle safe-room scene"','aria-label="3D technical shelter and forecourt rehearsal"')


# R22p: reduce existing environmental ambience slightly during local forecourt lines.
change("return {water:x>=0&&x<=200?.60:.22,machine:.07};", """const localForecourt=['supplies','farewell'].includes(s.dialogue?.id)&&['return','farewell'].includes(s.stage)&&Math.hypot(x-g.anchors.farewell[0],y-g.anchors.farewell[1])<=3;\n return {water:(x>=0&&x<=200?.60:.22)*(localForecourt?.72:1),machine:.07*(localForecourt?.65:1)};""")

# R22q reconciliation: exact approved dialogue register rows 160–161 supersede early working hint phrasing.
change("Follow the engraved line. The marks facing one another should agree.","Follow the engraved line. The marks facing each other should agree.")
change("Check the little index notch on each piece against its socket. A piece can fit but be turned wrong.","Check the little notches. A piece can fit but still be turned the wrong way.")


# R22r: live inspection interruption, preserve the unfinished exact dialogue.
change("warningIndex:0,encounterElapsed:null,", "warningIndex:0,encounterElapsed:null,inspectionElapsed:null,deferredInspection:null,inspectionResumed:false,")
change("function sceneLines(id){", """function sceneLines(id){
 if(id==='postbattle'&&s.deferredInspection)return [...scenes.postbattle.slice(0,8),...s.deferredInspection.lines,...scenes.postbattle.slice(8)];
 """)
change("s.dialogue={id,index:0,next};say(sceneLines(id)[0]);", "s.dialogue={id,index:0,next};if(id==='inspection')s.inspectionElapsed=0;say(sceneLines(id)[0]);")
change("function advanceDialogue(){", """// Prototype timing, not a new narrative date or locked cinematic duration.
const INSPECTION_ALERT_DELAY=5;
function interruptInspection(reason){
 const d=s.dialogue;if(s.stage!=='talk'||d?.id!=='inspection'||s.deferredInspection)return false;
 // The current authored line may have been cut short: replay it once in shelter with the rest.
 s.deferredInspection={fromIndex:d.index,lines:scenes.inspection.slice(d.index),reason};
 s.dialogue=null;s.stage='warning';s.warningIndex=0;s.encounterElapsed=0;s.inspectionElapsed=null;
 speechSynthesisSafe();save();timer=0;update();return true;
}
function advanceDialogue(){""")
change("if(d.id==='farewell'&&!(s.link", "if(d.id==='inspection'){interruptInspection('fast-advance');return} if(d.id==='farewell'&&!(s.link")
change("if(d.id==='inspection'){s.warningIndex=0;s.encounterElapsed=0;save();timer=0}", "if(d.id==='postbattle'){s.inspectionResumed=true}")
change("if(s.failed||s.completed||s.encounterElapsed===null)return;\n s.encounterElapsed=Math.min(ENCOUNTER_END,s.encounterElapsed+Math.max(0,dt));", """if(s.failed||s.completed)return;
 dt=Math.max(0,Number.isFinite(dt)?dt:0);
 if(s.stage==='talk'&&s.dialogue?.id==='inspection'){
  const remaining=INSPECTION_ALERT_DELAY-s.inspectionElapsed;
  if(dt<remaining){s.inspectionElapsed+=dt;return}
  dt-=remaining;if(!interruptInspection('elapsed'))return;
 }
 if(s.encounterElapsed===null)return;
 s.encounterElapsed=Math.min(ENCOUNTER_END,s.encounterElapsed+dt);""")
change("if(s.stage==='after')return !near(spots.shelter);", "if(s.stage==='warning')return true;\n if(s.stage==='after')return !near(spots.shelter);")
change("function sceneActionLabel(){", "function sceneActionLabel(){\n if(s.stage==='warning')return 'Watcher warning in progress';")

# R22s: import the same verified event/checkpoint reader used by the M7 adapter.
change("function reset(){return {stage:'home'", (root.parent/'eli-arc/history.cjs').read_text()+"\nconst eliCampaign=createEliHistory();\nfunction initialEliHistory(){try{return eliCampaign.read(window.sessionStorage)}catch{return 'unknown'}}\nfunction reset(){return {stage:'home'")
change('eliHistory:"unknown",workerBriefed', 'eliHistory:initialEliHistory(),workerBriefed')
# R24b: use the same campaign guidance presenter as M7, restricted to M19 and its known next entry.
objective_data=json.loads((root.parent/'objectives/campaign.json').read_text())
nodes=[n for n in objective_data['nodes'] if n['mission']==19 or (n['mission']==20 and n['id']=='M20-O01')]
assert len(nodes)==7
nodes[0]['activationAfter']=None
change("const objectives={home:", (root.parent/'objectives/guidance.js').read_text()+"\n"+(root.parent/'objectives/m19-guidance.js').read_text()+"\nconst m19ObjectiveData="+json.dumps({'nodes':nodes},ensure_ascii=False,separators=(',',':'))+";\nconst narrativeGuidance=createM19Guidance(createObjectiveGuidance(m19ObjectiveData));\nconst objectives={home:")
# Leave existing object declaration available as a regression reference; active HUD comes from the presenter.
change('<div id="objective" role="status"></div>', '<section id="mainGuidance" aria-label="Main story guidance"><span id="objectiveLabel">MAIN STORY · PINNED</span><div id="objective" role="status"></div><p id="guidanceDetail"></p><p id="guidanceDirection"></p></section>')
change('</style></head><body><main>', """#mainGuidance{position:sticky;top:env(safe-area-inset-top,0px);z-index:4;border:1px solid var(--line);border-radius:8px;background:#182327;padding:8px 12px;margin:10px 0}#mainGuidance #objective{margin:3px 0}#objectiveLabel,#guidanceDirection{font-size:12px;color:var(--muted)}#guidanceDetail,#guidanceDirection{margin:3px 0;line-height:1.25}#guidanceDirection:empty{display:none}#objectiveJournal{margin:8px 0;color:var(--muted);font-size:13px}#objectiveHistory{padding-left:20px}#objectiveHistory li{margin:4px 0}@media(max-height:500px){#mainGuidance{padding:5px 8px}#mainGuidance #objective{font-size:15px}#guidanceDetail{font-size:12px}#objectiveLabel,#guidanceDirection{font-size:11px}}
</style></head><body><main>""")
change('<p id="journal"></p><div id="recovery">','<p id="journal"></p><details id="objectiveJournal"><summary>Completed main objectives</summary><ol id="objectiveHistory"></ol></details><div id="recovery">')
change('completed:false,failed:false,history:[]','completed:false,failed:false,failedFrom:null,history:[]')
change("s.failed=true;s.stage='failed';", "s.failedFrom=s.stage;s.failed=true;s.stage='failed';")
change("function update(){ presence.tick(s,0,powerBusy());sync3D(); $('line').style.whiteSpace='pre-line';$('objective').textContent=objectives[s.stage];", """function objectiveView(){return narrativeGuidance.view(s,{spots,local:mapPresentation().local,nearCount:countBank('near'),farCount:countBank('far')})}
let objectiveRenderKey='',objectiveJournalKey='';
function renderGuidance(){
 const v=objectiveView(),key=JSON.stringify([v.main?.id,v.detail,v.direction,v.navigation,v.failed,v.completed.map(x=>x.id)]);
 if(key===objectiveRenderKey)return;objectiveRenderKey=key;
 $('objectiveLabel').textContent=v.failed?'MISSION FAILED · MAIN STORY PINNED':'MAIN STORY · PINNED';
 $('objective').textContent=v.main?.text||'Restore checkpoint';
 $('guidanceDetail').textContent=v.detail;
 $('guidanceDirection').textContent=v.direction?v.navigation+' · '+(v.direction==='nearby'?'nearby':'direction: '+v.direction+' on local map'):v.navigation?'Known destination: '+v.navigation:'';
 const journalKey=v.completed.map(x=>x.id).join(',');
 if(journalKey!==objectiveJournalKey){objectiveJournalKey=journalKey;$('objectiveHistory').replaceChildren(...v.completed.map(n=>{const li=document.createElement('li');li.textContent=n.text;return li}))}
}
function update(){ presence.tick(s,0,powerBusy());sync3D(); $('line').style.whiteSpace='pre-line';renderGuidance();""")
change("if(s.repair||['after','tag','return','farewell'].includes(s.stage))updateInteraction();", "renderGuidance();if(s.repair||['after','tag','return','farewell'].includes(s.stage))updateInteraction();")
# Offscreen indicators only for already-known local targets; no new regional pins or reveal.
change("const jackVisual={...motion.jack,pos:[s.pos.x,s.pos.y],name:'Jack'};", """const guide=objectiveView(),known=guide.target;
 if(known){let x=px(known[0]),y=py(known[1]);if(x<20||x>W-20||y<20||y>H-20){
  const dx=x-W/2,dy=y-H/2,ratio=Math.min((W/2-18)/Math.max(Math.abs(dx),.01),(H/2-18)/Math.max(Math.abs(dy),.01)),gx=W/2+dx*ratio,gy=H/2+dy*ratio;
  ctx.save();ctx.translate(gx,gy);ctx.rotate(Math.atan2(dy,dx));ctx.fillStyle='#e8bf79';ctx.beginPath();ctx.moveTo(10,0);ctx.lineTo(-6,-6);ctx.lineTo(-6,6);ctx.closePath();ctx.fill();ctx.restore();
 }}
 const jackVisual={...motion.jack,pos:[s.pos.x,s.pos.y],name:'Jack'};""")
# Both map views retain the same search ring and discovery mask. A textual
# current destination is available without exposing any extra coordinates.
change(":'No active communications search ring.')}", ":'No active communications search ring.');const g=objectiveView();if(!g.failed&&g.main?.anchor) $('mapCaption').textContent+=' · Main story: '+({Home:'Mercer residence',Dam:'Hawthorne Dam',Rail:'Refuge'}[g.main.anchor]||g.main.anchor)}")
change("window.m19test={setEliHistory,setHintMode,", "window.m19test={setEliHistory,setHintMode,objectiveView,")
# R27 linked checkpoint: persist committed objective + world, separate safe resume from death retry.
change("function save(){checkpoint=copy(s);checkpointPresence=presence.snapshot()}", "function save(){checkpoint=copy(s);checkpointPresence=presence.snapshot();persistDam()}")
change("if(d.id==='bench'){if(!s.cluePresented)", "if(d.id==='radio')save();if(d.id==='bench'){if(!s.cluePresented)")
change("say('Mission failed — '+reason);update()", "say('Mission failed — '+reason);persistDam();update()")
change("timer=0;speechSynthesisSafe();update()}\nfunction speechSynthesisSafe", "timer=0;speechSynthesisSafe();persistDam();update()}\nfunction speechSynthesisSafe")
change("checkpoint.hintNotes=copy(s.hintNotes)}", "checkpoint.hintNotes=copy(s.hintNotes);persistDam()}")
change('<div id="recovery">','<p id="damSaveStatus" class="note" role="status"></p><div id="recovery"><button id="savePosition">Save position</button>')
change("function update(){ presence.tick(s,0,powerBusy());", "function update(){ $('damSaveStatus').textContent=damSaveMessage; presence.tick(s,0,powerBusy());")
change("let keys=new Set(),last=performance.now();",(root.parent/'objectives/persistence.js').read_text()+"\n"+(root.parent/'objectives/m19-linked-save.js').read_text()+"\n"+(root/'linked-runtime.js').read_text()+"\nlet keys=new Set(),last=performance.now();")
change("$('action').onclick=action;", "$('action').onclick=action;$('savePosition').onclick=saveDamPosition;")
change("$('restart').onclick=()=>{powerMotion=null;", "$('restart').onclick=()=>{if(!clearDamLinked())return;powerMotion=null;")
change("checkpointPresence=null;timer=0;speechSynthesisSafe();update()};$('retry')", "checkpointPresence=null;timer=0;speechSynthesisSafe();if(damLinked){try{damLinked.write(damPair(s,presence.snapshot()));damSaveMessage='New linked rehearsal checkpoint saved.'}catch(e){damSaveMessage='New rehearsal not saved. '+e.message}}update()};$('retry')")
change("}update();requestAnimationFrame(frame);", "}initDamLinked();update();requestAnimationFrame(frame);")
change("window.m19test={setEliHistory,setHintMode,objectiveView,", "window.m19test={setEliHistory,setHintMode,objectiveView,saveDamPosition,linkedState:()=>damLinked?.inspect()??null,")
# R28: actual receiving review link only after confirmed linked completion.
change('<p id="damSaveStatus" class="note" role="status"></p>', '<p id="damSaveStatus" class="note" role="status"></p><p id="refugeContinuation" hidden><a style="display:inline-flex;align-items:center;min-height:44px;padding:10px 12px;border:1px solid #506d70;border-radius:7px;color:#e5eae8;background:#25383b;text-decoration:none" href="../m20-entry/index.html">Continue toward Refuge · transition rehearsal</a></p>')
change("$('damSaveStatus').textContent=damSaveMessage;", "$('damSaveStatus').textContent=damSaveMessage;let continuation=false;if(s.completed){try{const saved=damLinked?.inspect();continuation=saved?.objectives.active==='M20-O01'&&saved.resume.world.completed===true&&JSON.stringify(saved.resume.world.handoff)===JSON.stringify(s.handoff)}catch{}}$('refugeContinuation').hidden=!continuation;")
(root/'index.html').write_text(s)
