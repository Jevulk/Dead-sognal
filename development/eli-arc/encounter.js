// Mission 7 E06 isolated rehearsal. Meter-like units are provisional local
// blocking only; regional atlas pixels must never be converted to these units.
(function(root,factory){if(typeof module!=='undefined'&&module.exports)module.exports=factory(require('./history.cjs').createEliHistory);else root.createEliEncounter=factory(root.createEliHistory)})(typeof globalThis!=='undefined'?globalThis:this,function(createHistory){
 const H=createHistory(),slotKey=id=>'dead-signal-m7-e06-rehearsal-v2:'+id;
 const lines=[
 ["Eli's mother","We don't know where we're supposed to go."],
 ["Jack","Come on. Let's get you somewhere safe."],
 ["Eli","Are you looking for somebody too?"],
 ["Jack","My wife and daughter."],
 ["Eli","I hope you find them."],
 ["Jack","Thanks, buddy."],
 ["Jack","When you get that cab off the door, wake me."],
 ["Dispatcher","You'll hear it."],
 ["Recovery lead","South door's clear. Who's got the panel key?"]
 ];
 const layout={width:18,height:12,wallX:9,door:[4,8],approach:[7,4.4,8.62,7.6],safe:[12,3,17,9],rest:[10.1,6],r:.28};
 const copy=x=>JSON.parse(JSON.stringify(x)),dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
 function walkable(p){return Number.isFinite(p?.x)&&Number.isFinite(p?.y)&&p.x>=.3&&p.x<=17.7&&p.y>=.3&&p.y<=11.7&&(Math.abs(p.x-9)>.38||p.y>=4.3&&p.y<=7.7)}
 function safe(p){let [x,y,X,Y]=layout.safe;return p.x>=x+.28&&p.x<=X-.28&&p.y>=y+.28&&p.y<=Y-.28}
 function inApproach(p){const [x,y,X,Y]=layout.approach;return walkable(p)&&p.x>=x&&p.x<=X&&p.y>=y&&p.y<=Y}
 const canMeet=s=>inApproach(s.jack)&&dist(s.jack,s.mother)<2.1&&dist(s.jack,s.eli)<2.1;
 const start=()=>({version:2,approached:false,phase:'approach',line:null,jack:{x:2,y:6},mother:{x:8,y:5.1},eli:{x:8,y:6.9},history:H.initial(),preRest:false,dawn:false});
 const phases=['approach','meeting','escort','farewell','free','restTalk','rest','dawn','complete'];
 function valid(s){
  if(s?.version!==2||!phases.includes(s.phase)||![s.jack,s.mother,s.eli].every(walkable)||!H.valid(s.history)||typeof s.preRest!=='boolean'||typeof s.dawn!=='boolean')return false;
  const i=phases.indexOf(s.phase),l=s.line;
  if(s.approached!==(i>=1)||i===1&&!canMeet(s))return false;
  if(s.history.met!==(i>=2)||s.history.safe!==(i>=3)||s.history.farewell!==(i>=4)||s.preRest!==(i>=6)||s.dawn!==(i>=7)||s.history.completed!==(i>=8))return false;
  if(i>=3&&(!safe(s.mother)||!safe(s.eli)))return false;
  return i===1?[0,1].includes(l):i===3?[2,3,4,5].includes(l):i===5?[6,7].includes(l):i===7?l===8:l===null;
 }
 const load=(storage,id)=>{try{const s=JSON.parse(storage?.getItem(slotKey(id)));return valid(s)?s:start()}catch{return start()}};
 // These flags must be delivered by the actual mission, not synthesized by this
 // adapter. The standalone rehearsal uses an explicitly labelled fixture.
 const ready=e=>e?.localPower===true&&e.route12Amendment===true&&e.ashfordApproach===true&&e.vehicleLanesBlocked===true;
 function create({storage=null,id='review',prior=null}={}){
  if(typeof id!=='string'||!/^[-a-zA-Z0-9_]{1,40}$/.test(id))throw Error('Invalid rehearsal save slot');
  let s=load(storage,id),saved=!!storage;
  // Resume cannot bypass earlier mission prerequisites in a different context.
  if(!ready(prior)&&s.phase!=='approach')s=start();
  function save(){try{storage.setItem(slotKey(id),JSON.stringify(s));saved=true}catch{saved=false}return saved}
  function setPhase(phase,line=null){s.phase=phase;s.line=line;save()}
  function event(name){s.history=H.transition(s.history,name)}
  function step(p,x,y){const q={x:p.x+x,y:p.y+y};if(walkable(q)){p.x=q.x;p.y=q.y;return true}return false}
  function towards(p,target,dt,speed){const d=dist(p,target);if(d<1e-8)return;let n=Math.min(d,speed*dt);step(p,(target.x-p.x)*n/d,(target.y-p.y)*n/d)}
  // NPCs cross the actual door opening, then walk to separate sheltered positions.
  // If Jack moves too far ahead they wait; he can return and regroup.
  function follow(p,dest,lane,dt){
   if(safe(p))return;
   if(dist(p,s.jack)>6)return;
   const target=p.x<8.45?{x:8.45,y:lane}:p.x<9.6?{x:10,y:lane}:dest;
   // Wait before the door until Jack has intentionally approached it.
   if(p.x<8.45&&s.jack.x<5.5)return;
   if(p.x>=8.45&&p.x<9.6&&s.jack.x<8)return;
   if(p.x>=9.6&&s.jack.x<10)return;
   towards(p,target,dt,1.35);
  }
  function triggerMeeting(){if(!ready(prior)||s.phase!=='approach'||!canMeet(s))return false;s.approached=true;setPhase('meeting',0);return true}
  function tick(dx,dy,dt){
   if(!Number.isFinite(dx)||!Number.isFinite(dy)||!Number.isFinite(dt)||dt<=0)return;
   dt=Math.min(dt,.05);
   if(!['approach','escort','free'].includes(s.phase))return;
   const mag=Math.hypot(dx,dy);if(mag>0){const x=dx/Math.max(1,mag)*2.25*dt,y=dy/Math.max(1,mag)*2.25*dt;step(s.jack,x,y)|| (step(s.jack,x,0),step(s.jack,0,y))}
   if(s.phase==='approach'&&mag>0&&triggerMeeting())return;
   if(s.phase==='escort'){
    follow(s.mother,{x:14,y:5.1},5.1,dt);follow(s.eli,{x:14,y:6.9},6.9,dt);
    if(safe(s.mother)&&safe(s.eli)&&safe(s.jack)&&dist(s.jack,s.mother)<5&&dist(s.jack,s.eli)<5){event('reachSafety');setPhase('farewell',2)}
   }
  }
  function action(){
   if(!ready(prior))return false;
   if(s.phase==='approach')return triggerMeeting()
   if(s.phase==='meeting'){if(s.line===0){s.line=1;save()}else{event('meet');setPhase('escort')}return true}
   if(s.phase==='farewell'){if(s.line<5){s.line++;save()}else{event('farewell');setPhase('free')}return true}
   if(s.phase==='free'&&dist(s.jack,{x:layout.rest[0],y:layout.rest[1]})<1.4){setPhase('restTalk',6);return true}
   if(s.phase==='restTalk'){if(s.line===6){s.line=7;save()}else{s.preRest=true;setPhase('rest')}return true}
   return false;
  }
  // The authored recovery montage needs to emit this event. The review UI
  // explicitly simulates it, not an assertion of real preceding gameplay.
  function dawnEvent(e){
   if(s.phase!=='rest'||e?.serviceDoorExposed!==true||e?.vehicleLanesBlocked!==true||!ready(prior)||!H.canFinishM7(s.history))return false;
   s.dawn=true;setPhase('dawn',8);return true;
  }
  function finishDawn(){if(s.phase!=='dawn'||!ready(prior)||!s.preRest||!s.dawn||!H.canFinishM7(s.history))return false;event('completeM7');setPhase('complete');return true}
  function handoff(session){return s.phase==='complete'&&saved&&H.write(session,s.history)}
  return {state:()=>copy(s),tick,action,dawnEvent,finishDawn,handoff,save,saved:()=>saved,reset(){s=start();save()},layout,lines,walkable,safe,inApproach,canMeet:()=>s.phase==='approach'&&ready(prior)&&canMeet(s)};
 }
 create.validateState=valid;
 return create;
});
