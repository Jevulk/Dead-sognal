const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const data=require('./campaign.json'),m=require('../mission_continuity.json'),geo=require('../ashford_geography.json');
const create=require('./guidance.js'),m7=require('./m7-guidance.js'),encounter=require('../eli-arc/encounter.js');
let checks=0;const eq=(a,b)=>{assert.deepEqual(a,b);checks++},ok=x=>{assert.ok(x);checks++};
const nodes=data.nodes,main=nodes.filter(n=>n.mode!=='optional'),by=new Map(nodes.map(n=>[n.id,n]));
eq(by.size,nodes.length);eq(data.missionChain.length,20);eq(main.length,96);
for(let i=0;i<main.length;i++){
 const n=main[i];eq(n.activationAfter,main[i-1]?.id??null);eq(n.next,main[i+1]?.id??null);ok(n.successEvidence);ok(n.source);ok(n.completionEvent);ok(n.failurePolicy);ok(n.knowledgeGate);if(n.marker.anchor)ok(geo.atlas.pins[n.marker.anchor]);
 if(n.mode==='cinematic')eq(n.text,null);
 const p=create(data).present({active:n.id,completed:[n.id,main[i-1]?.id,main[i-1]?.id,main[i+1]?.id],knownAnchors:[]});
 eq(p.tracking,'main_pinned');if(p.main){eq(p.main.id,n.id);eq(p.main.anchor,null)}eq(p.completed.some(x=>x.id===n.id||x.id===main[i+1]?.id),false);eq(new Set(p.completed.map(x=>x.id)).size,p.completed.length);eq(create(data).present({active:n.id,cinematic:true}).main,null);
}
for(const mission of m.missions){let rows=mission.id===1?mission.sceneSequence:mission.objectiveReview?.sceneCoverage||[];for(const row of rows)ok(nodes.some(n=>n.mission===mission.id&&n.scene===(row.evidenceId||row.id||row.scene)))}
for(const x of data.missionChain){eq(by.get(x.entry).mission,x.mission);eq(by.get(x.exit).mission,x.mission);if(x.nextMission)eq(by.get(by.get(x.exit).next).mission,x.nextMission)}
const p=create(data),opt=nodes.find(n=>n.mode==='optional'),after=main.find(n=>n.id==='M07-O04');eq(opt.next,null);eq(by.get('M07-O02').next,after.id);
eq(p.present({active:after.id,selectedSide:opt.id}).side,null);eq(p.present({active:after.id,selectedSide:opt.id,acceptedSides:[opt.id]}).side.id,opt.id);eq(p.present({active:after.id,selectedSide:null,acceptedSides:[opt.id]}).main.id,after.id);
eq(by.get('M19-O05').text,'Repair Dam Communications');eq(by.get('M19-O05').marker.visibility,'discovery_gated_existing_dam_ring');eq(p.present({active:'M19-O05',knownAnchors:[]}).main.anchor,null);eq(p.present({active:'M19-O05',knownAnchors:['Dam']}).main.markerPolicy,'discovery_gated_existing_dam_ring');eq(by.get('M20-O01').text,'Return to Refuge');
const prior={localPower:true,route12Amendment:true,ashfordApproach:true,vehicleLanesBlocked:true},g=encounter({prior}),adapter=m7(p);
let s=g.state(),v=adapter.view(s,g.layout);eq(v.main.id,'M07-O06');eq(v.completed.length,0);let original=JSON.stringify(s);for(let i=0;i<20;i++)eq(adapter.view(s,g.layout).main.id,'M07-O06');eq(JSON.stringify(s),original);for(let i=0;i<12;i++)g.tick(1,0,.05);eq(adapter.view(g.state(),g.layout).main.id,'M07-O06');for(let i=0;i<70;i++)g.tick(1,0,.05);eq(adapter.view(g.state(),g.layout).main.id,'M07-O07');
g.action();g.action();eq(adapter.view(g.state(),g.layout).main.id,'M07-O08');
for(let i=0;i<200&&g.state().phase==='escort';i++){let q=g.state().jack;g.tick(q.x<13?1:0,q.y<5.9?1:q.y>6.1?-1:0,.05)}eq(adapter.view(g.state(),g.layout).main.id,'M07-O09');for(let i=0;i<4;i++)g.action();eq(adapter.view(g.state(),g.layout).main.id,'M07-O10');
for(let i=0;i<35;i++)g.tick(0,1,.05);eq(adapter.view(g.state(),g.layout).main.id,'M07-O10');ok(adapter.view(g.state(),g.layout).direction);eq(g.state().history.completed,false);
// Guidance route diverts through door, not a line across the wall. No game state mutation.
const fake={...g.state(),jack:{x:6,y:1}};v=adapter.view(fake,g.layout);eq(v.main.id,'M07-O10');eq(v.routeTarget,[8.35,6]);eq(adapter.view({...fake,jack:{x:11,y:1},phase:'approach'},g.layout).routeTarget,[9.65,6]);
for(const [phase,id] of [['restTalk','M07-O11'],['dawn','M07-O13'],['complete','M08-O01']])eq(adapter.view({...g.state(),phase},g.layout).main.id,id);
eq(adapter.view({...g.state(),phase:'rest'},g.layout).main,null);eq(adapter.view({...g.state(),phase:'rest'},g.layout).target,null);eq(adapter.view({...g.state(),phase:'complete'},g.layout).target,null);
console.log('PASS '+checks+' campaign objective chain, source coverage, knowledge gates, active HUD, optional tracking and M7 real progression assertions');
