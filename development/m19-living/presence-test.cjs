const assert=require('node:assert/strict'),{createPresence,presenceMix}=require('./presence.js'),{createZoneAudio}=require('./runtime.js');
const g=require('../m19-physical/geometry.json'),candidate=require('../m19-powerhouse/candidate.json');g.collision_rects.push(...candidate.footprints);
const r=g.player.radius,clear=(x,y)=>[[0,0],[r,0],[-r,0],[0,r],[0,-r]].every(([dx,dy])=>g.rooms.some(({rect:[a,b,c,d]})=>x+dx>=a&&x+dx<=c&&y+dy>=b&&y+dy<=d))&&!g.collision_rects.some(({rect:[a,b,c,d]})=>Math.hypot(Math.max(a-x,0,x-c),Math.max(b-y,0,y-d))<r)&&!g.walls.some(w=>Math.hypot((w.axis==='x'?x:y)-w.fixed,Math.max(w.lo-(w.axis==='x'?y:x),0,(w.axis==='x'?y:x)-w.hi))<r+.08);
let checks=0;const eq=(a,b)=>{assert.equal(a,b);checks++},ok=a=>{assert.ok(a);checks++};
const p=createPresence(g,clear),snap=()=>p.snapshot(),s={stage:'travel',pos:{x:-42,y:-15},dialogue:null,line:'',failed:false,completed:false};
const serial=()=>JSON.stringify(s);
let frameCount=0;
function tick(n=1){let orig=serial();for(let i=0;i<n;i++){p.tick(s,.05);for(let c of Object.values(snap().actors))ok(clear(...c.pos));frameCount++}eq(serial(),orig)}
p.reset(s);eq(Object.keys(p.paths).length,10);eq(snap().resyncs,0);
s.stage='warning';tick(20);eq(snap().actors.Walter.mode,'idle');
s.stage='combat';tick(2);eq(snap().actors.Walter.mode,'walk');const start=snap().actors.Walter.pos;tick(20);ok(Math.hypot(...snap().actors.Walter.pos.map((v,i)=>v-start[i]))>.5);
tick(600);for(let n of ['Walter','Eli','Worker A']){eq(snap().actors[n].mode,'shelter');eq(JSON.stringify(snap().actors[n].pos),JSON.stringify(snap().actors[n].goal))}
s.stage='after';s.pos={x:-40,y:-30};s.dialogue={id:'postbattle'};s.line='Eli: What were those things?';tick();eq(snap().actors.Eli.mode,'speak');eq(snap().actors.Walter.mode,'listen');eq(snap().resyncs,0);
s.stage='tag';s.dialogue=null;tick(750);eq(snap().actors.Walter.mode,'idle');eq(JSON.stringify(snap().actors.Walter.pos),JSON.stringify(snap().actors.Walter.goal));
s.pos={x:-42,y:-15};s.dialogue={id:'bench'};s.line='Walter: Listen.';tick();eq(snap().actors.Walter.mode,'speak');
s.dialogue=null;s.stage='cross';tick(600);s.pos={x:213.7,y:-11.2};s.dialogue={id:'far'};s.line='Worker B: We can hear our own set.';tick();eq(snap().actors['Worker B'].mode,'speak');
s.stage='puzzle';s.dialogue=null;tick(600);s.pos={x:222.75,y:-8.9};p.tick(s,.05,true);eq(snap().jack.mode,'interact');
s.stage='ack';s.dialogue={id:'ack'};s.line='Walter (local link test): There it is.';tick();eq(snap().actors.Walter.mode,'idle');eq(snap().actors['Worker B'].mode,'listen');
s.stage='return';s.dialogue=null;tick(600);s.stage='farewell';s.pos={x:-55,y:-15};s.dialogue={id:'farewell'};s.line='Eli: You coming back?';tick();eq(snap().actors.Eli.mode,'speak');eq(snap().resyncs,0);
s.failed=true;let frozen=snap().actors.Eli.pos;tick(10);eq(snap().actors.Eli.mode,'frozen');eq(JSON.stringify(snap().actors.Eli.pos),JSON.stringify(frozen));eq(presenceMix(g,s).machine,0);
s.failed=false;s.stage='travel';s.dialogue=null;s.pos={x:-42,y:-15};p.reset(s);s.pos.x+=.1;tick();eq(snap().jack.mode,'walk');tick(50);eq(snap().jack.mode,'idle');
// Rapid stage advances cannot displace the speaker from canonical dialogue anchors.
// This is an explicit presentation resynchronization, not gameplay movement or a new gate.
s.stage='combat';tick();s.stage='after';s.pos={x:-40,y:-30};s.dialogue={id:'postbattle'};tick();ok(snap().resyncs>0);eq(JSON.stringify(snap().actors.Eli.pos),JSON.stringify(snap().actors.Eli.goal));
p.reset(s);eq(snap().resyncs,0);eq(snap().actors.Eli.mode,'idle');
eq(presenceMix(g,{stage:'puzzle',pos:{x:-14,y:-17}}).machine,.5);eq(presenceMix(g,{stage:'cross',pos:{x:100,y:0}}).water,.6);eq(presenceMix(g,{stage:'home',pos:{x:100,y:0}}).water,0);
let sources=[],button={setAttribute(){}};let audio=createZoneAudio(url=>{let a={url,volume:0,paused:true,play(){this.paused=false;return Promise.resolve()},pause(){this.paused=true}};sources.push(a);return a},button);
eq(sources.length,0);eq(audio.toggle(),true);eq(sources.length,2);for(let i=0;i<60;i++)audio.tick({water:.4,machine:.2},.05);ok(audio.state().water>.39);ok(audio.state().machine>.19);audio.visibility(true);eq(audio.state().water,0);ok(sources.every(a=>a.paused));audio.visibility(false);ok(sources.every(a=>!a.paused));eq(audio.toggle(),false);ok(sources.every(a=>a.paused));eq(audio.state().machine,0);
console.log('PASS '+checks+' direct presence/audio checks across '+frameCount+' sampled frames, 10 routes; no gameplay mutation; rapid dialogue resync tested');
