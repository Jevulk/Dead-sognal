const assert=require('node:assert/strict'),create=require('./encounter.js'),H=require('./history.cjs');
const m=new Map(),storage={getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v)},sessionMap=new Map(),session={getItem:k=>sessionMap.get(k)??null,setItem:(k,v)=>sessionMap.set(k,v)};
const prior={localPower:true,route12Amendment:true,ashfordApproach:true,vehicleLanesBlocked:true};
let checks=0;const eq=(a,b)=>{assert.deepEqual(a,b);checks++};
let g=create({storage,prior,id:'one'});
function st(){return g.state()}
function tick(dx,dy,n){for(let i=0;i<n;i++){g.tick(dx,dy,.05);const s=st();for(const p of [s.jack,s.mother,s.eli])eq(g.walkable(p),true)}}
function advance(){eq(g.action(),true)}
function reopen(){let s=st();g=create({storage,prior,id:'one'});eq(st(),s)}
eq(g.action(),false);eq(g.dawnEvent({serviceDoorExposed:true,vehicleLanesBlocked:true}),false);eq(g.finishDawn(),false);eq(g.handoff(session),false);
tick(1,0,12);eq(st().phase,'approach');eq(st().approached,false);eq(g.action(),false);tick(1,0,50);eq(st().phase,'meeting');eq(st().line,0);eq(st().approached,true);eq(g.inApproach(st().jack),true);reopen();advance();reopen();advance();eq(st().history.met,true);eq(st().phase,'escort');eq(st().history.safe,false);
eq(g.action(),false);eq(g.handoff(session),false);
tick(0,-1,35);tick(1,0,85);eq(st().jack.x<9,true);eq(st().history.safe,false); // wall cannot be crossed outside door
tick(0,1,35); // back toward open door
for(let i=0;i<200&&st().phase==='escort';i++){let p=st().jack;tick(p.x<13?1:0,p.y<5.9?1:p.y>6.1?-1:0,1)}
eq(st().phase,'farewell');eq(g.safe(st().mother),true);eq(g.safe(st().eli),true);eq(g.safe(st().jack),true);eq(st().history.safe,true);reopen();
for(let i=2;i<=5;i++){eq(st().line,i);advance();reopen()}
eq(st().phase,'free');eq(st().history.farewell,true);eq(H.canFinishM7(st().history),true);eq(st().history.completed,false);eq(g.handoff(session),false);
eq(g.action(),false); // don't commit to overnight from the protected zone
for(let i=0;i<50&&st().jack.x>10.15;i++)tick(-1,0,1);
advance();eq(st().phase,'restTalk');advance();advance();eq(st().phase,'rest');eq(st().preRest,true);eq(st().dawn,false);reopen();
eq(g.finishDawn(),false);eq(g.dawnEvent({serviceDoorExposed:false,vehicleLanesBlocked:true}),false);eq(g.dawnEvent({serviceDoorExposed:true,vehicleLanesBlocked:false}),false);
eq(g.dawnEvent({serviceDoorExposed:true,vehicleLanesBlocked:true}),true);eq(st().phase,'dawn');eq(st().line,8);eq(H.historyForM19(st().history),'met');reopen();eq(g.finishDawn(),true);eq(st().phase,'complete');reopen();eq(g.handoff(session),true);eq(H.read(session),'helped');eq(g.finishDawn(),false);
let another=create({storage,prior,id:'two'});eq(another.state().history,H.initial());eq(another.handoff(session),false);
let missing=create({storage,prior:{...prior,route12Amendment:false},id:'one'});eq(missing.state().phase,'approach');eq(missing.action(),false);
// Reject remote, behind-wall, interior, and missing prerequisite triggers.
const fixture=create({storage,prior,id:'negative'}).state();
for(const jack of [{x:6.5,y:6},{x:8,y:3},{x:10,y:6},{x:13,y:6}]){
 storage.setItem('dead-signal-m7-e06-rehearsal-v2:negative',JSON.stringify({...fixture,jack}));
 const no=create({storage,prior,id:'negative'});eq(no.action(),false);no.tick(0,0,.05);eq(no.state().phase,'approach');eq(no.state().approached,false);
}
storage.setItem('dead-signal-m7-e06-rehearsal-v2:negative',JSON.stringify({...fixture,jack:{x:7.5,y:6}}));
const noPrior=create({storage,prior:{...prior,localPower:false},id:'negative'});noPrior.tick(.1,0,.05);eq(noPrior.action(),false);eq(noPrior.state().phase,'approach');
const completed=st();
storage.setItem('dead-signal-m7-e06-rehearsal-v1:legacy',JSON.stringify({...completed,version:1}));eq(create({storage,prior,id:'legacy'}).state().phase,'approach');
storage.setItem('dead-signal-m7-e06-rehearsal-v2:negative',JSON.stringify({...completed,approached:false}));eq(create({storage,prior,id:'negative'}).state().phase,'approach');
storage.setItem('dead-signal-m7-e06-rehearsal-v2:one',JSON.stringify({...completed,eli:{x:4,y:6}}));g=create({storage,prior,id:'one'});eq(st().phase,'approach');eq(g.handoff(session),false);
storage.setItem('dead-signal-m7-e06-rehearsal-v2:one','{broken');g=create({storage,prior,id:'one'});eq(st().phase,'approach');g.reset();eq(st().history,H.initial());
console.log('PASS '+checks+' M7 physical movement, collision, dialogue, checkpoint and earned M19 history assertions');
