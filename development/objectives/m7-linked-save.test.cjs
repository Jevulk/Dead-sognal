const assert=require('node:assert/strict'),fs=require('node:fs'),create=require('../eli-arc/encounter.js'),link=require('./m7-linked-save.js'),createGuidance=require('./guidance.js'),m7=require('./m7-guidance.js');
const data=require('./campaign.json'),nodes=data.nodes.filter(n=>n.mission===7&&n.runtime==='isolated_rehearsal'||n.mission===8&&n.runtime==='handoff_preview_only').map(n=>({...n}));nodes[0].activationAfter=null;nodes.at(-1).next=null;
const slice={nodes},nav=m7(createGuidance(slice)),prior={localPower:true,route12Amendment:true,ashfordApproach:true,vehicleLanesBlocked:true};
const m=new Map(),storage={getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)};
const key='dead-signal-m7-e06-linked-v1:review',oldKey='dead-signal-m7-e06-rehearsal-v2:review';m.set(oldKey,'legacy-world-untouched');
let checks=0,eq=(a,b)=>{assert.deepEqual(a,b);checks++},throws=(f,r)=>{assert.throws(f,r);checks++};
function open(id='review',st=storage,p=prior){const adapter=link({storage:st,data:slice,validateWorld:create.validateState,id});const game=create({storage:adapter.storage,prior:p,id});return {adapter,game}}
let {adapter:a,game:g}=open();eq(a.legacyAvailable,true);eq(g.save(),true);
function check(phase,id){eq(g.state().phase,phase);eq(g.saved(),true);const s=a.inspect();eq(s.world,g.state());eq(s.objectives.active,id);eq(s.view,createGuidance(slice).present({active:id,completed:s.objectives.completed,knownAnchors:['Shelter']}));eq(s.view.main?.id??null,nav.view(g.state(),g.layout).main?.id??null);const reload=open();eq(reload.game.state(),g.state());eq(reload.adapter.inspect(),s);g=reload.game;a=reload.adapter}
check('approach','M07-O06');
const initial=m.get(key);for(let i=0;i<12;i++)g.tick(1,0,.05);eq(g.state().phase,'approach');eq(m.get(key),initial);eq(g.save(),true);check('approach','M07-O06');
for(let i=0;i<70;i++)g.tick(1,0,.05);check('meeting','M07-O07');
g.action();check('meeting','M07-O07');g.action();check('escort','M07-O08');
for(let i=0;i<200&&g.state().phase==='escort';i++){let q=g.state().jack;g.tick(q.x<13?1:0,q.y<5.9?1:q.y>6.1?-1:0,.05)}check('farewell','M07-O09');
for(let i=0;i<4;i++)g.action();check('free','M07-O10');
const old=g.state();for(let i=0;i<30;i++)g.tick(0,1,.05);eq(g.state().phase,'free');eq(a.inspect().world,old);eq(g.save(),true);check('free','M07-O10');
for(let i=0;i<80;i++){const q=g.state().jack;if(Math.hypot(q.x-10.1,q.y-6)<1)break;g.tick(10.1-q.x,6-q.y,.05)}
eq(g.action(),true);check('restTalk','M07-O11');g.action();g.action();check('rest','M07-O12');
eq(g.dawnEvent({serviceDoorExposed:false,vehicleLanesBlocked:true}),false);check('rest','M07-O12');
eq(g.dawnEvent({serviceDoorExposed:true,vehicleLanesBlocked:true}),true);check('dawn','M07-O13');
eq(g.finishDawn(),true);check('complete','M08-O01');eq(a.inspect().objectives.completed, nodes.slice(0,-1).map(n=>n.id));eq(g.handoff(storage),true);
eq(m.get(oldKey),'legacy-world-untouched');
const good=m.get(key),fresh=open();eq(fresh.game.state().history.completed,true);
const stale=open();eq(g.save(),true);eq(stale.game.save(),false);eq(stale.game.handoff(storage),false);
const saved=m.get(key);for(const bad of [e=>e.world.phase='approach',e=>{let o=JSON.parse(e.objectives);o.active='M07-O06';e.objectives=JSON.stringify(o)},e=>e.generation++,e=>e.version=2]){const e=JSON.parse(saved);bad(e);m.set(key,JSON.stringify(e));const x=open();eq(x.game.state().phase,'approach');eq(x.game.save(),false);eq(m.get(key),JSON.stringify(e))}
m.set(key,saved);
const denied=open('review',storage,{...prior,localPower:false});eq(denied.game.state().phase,'approach');eq(denied.game.save(),false);eq(m.get(key),saved);
let fail=false;const unstable={...storage,setItem(k,v){if(fail)throw Error('quota');storage.setItem(k,v)}};const q=open('quota',unstable);eq(q.game.save(),true);const qkey='dead-signal-m7-e06-linked-v1:quota',before=m.get(qkey);fail=true;for(let i=0;i<70;i++)q.game.tick(1,0,.05);eq(q.game.state().phase,'meeting');eq(q.game.saved(),false);eq(m.get(qkey),before);eq(open('quota').game.state().phase,'approach');
const x=open();x.adapter.reset();x.game.reset();eq(x.game.saved(),true);eq(x.adapter.inspect().objectives.completed,[]);eq(m.get(oldKey),'legacy-world-untouched');
const html=fs.readFileSync(require('node:path').join(__dirname,'../eli-arc/index.html'),'utf8');eq(html.includes('createM7LinkedSave'),true);eq(html.includes('id="saveNow"'),true);eq(html.includes('M19-O05'),false);
console.log('PASS '+checks+' M7 actual interaction, linked checkpoint, free-roam save, reload, invalid save, quota, stale slot, and M8 handoff checks');
