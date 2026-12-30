const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const api=require('./objective-map.js'),g=require('../ashford_geography.json');
const m=api.fromGeography(g);let checks=0;function eq(a,b){assert.deepEqual(a,b);checks++}
eq(m.anchor,g.atlas.pins.Dam.slice(0,2));eq(m.frame,g.canvas);eq(m.radius,g.objectiveOverlays['M19-REPAIR-COMMS'].radius_px);
for(let phase of ['before','repair','acknowledged']){
 const s=api.reviewState(phase),a=api.stateFor(m,s,'atlas'),p=api.stateFor(m,s,'player');
 eq([a.regional,a.left,a.top,a.width,a.height],[p.regional,p.left,p.top,p.width,p.height]);
 eq(a.regional,phase==='repair'?'search':'hidden');eq(a.clip,'none');eq(p.clip.startsWith('ellipse('),true);
}
for(let committed of [false,true])for(let tag of [false,true])for(let repair of [false,true])for(let link of [false,true])for(let failed of [false,true])for(let completed of [false,true])for(let farTag of [false,true]){
 let s={committed,tag,repair,link,failed,completed,farTag,stage:'puzzle'},p=api.stateFor(m,s,'player'),active=committed&&tag&&repair&&!link&&!failed&&!completed;
 eq(p.regional,active?'search':'hidden');eq(p.local,active?(farTag?'terminal':'search'):'hidden');eq(p.artworkVisible,committed||completed);
}
for(const mutate of [x=>x.objectiveOverlays['M19-REPAIR-COMMS'].anchor[0]++,x=>x.atlas.pins.Dam[0]++,x=>x.canvas[0]++,x=>x.objectiveOverlays['M19-REPAIR-COMMS'].radius_px=0]){
 const copy=JSON.parse(JSON.stringify(g));mutate(copy);assert.throws(()=>api.fromGeography(copy));checks++;
}
const atlasFile=process.argv[2];
if(atlasFile){
 const html=fs.readFileSync(atlasFile,'utf8'),code=html.match(/function renderM19Objective\(\)\{[\s\S]*?\n\}\n/)[0];
 const nodes=Object.fromEntries(['m19ObjectivePanel','m19ObjectiveRing','m19ObjectiveNote','m19ObjectivePhase'].map(x=>[x,{hidden:true,style:{},value:'before'}]));
 const ctx={sharedAtlas:g,m:17,M19ObjectiveMap:api,$:x=>nodes[x]};vm.createContext(ctx);vm.runInContext(code,ctx);
 const draw=()=>vm.runInContext('renderM19Objective()',ctx);
 draw();eq(nodes.m19ObjectivePanel.hidden,false);eq(nodes.m19ObjectiveRing.hidden,true);
 nodes.m19ObjectivePhase.value='repair';draw();eq(nodes.m19ObjectiveRing.hidden,false);
 let p=api.stateFor(m,api.reviewState('repair'),'player');eq(nodes.m19ObjectiveRing.style,{left:p.left+'%',top:p.top+'%',width:p.width+'%',height:p.height+'%'});
 nodes.m19ObjectivePhase.value='acknowledged';draw();eq(nodes.m19ObjectiveRing.hidden,true);
 nodes.m19ObjectivePhase.value='repair';ctx.m=16;draw();eq(nodes.m19ObjectivePanel.hidden,true);eq(nodes.m19ObjectiveRing.hidden,true);
 ctx.m=17;ctx.sharedAtlas=null;draw();eq(nodes.m19ObjectiveRing.hidden,true);
}
console.log('PASS '+checks+' shared-map assertions'+(atlasFile?' including original atlas patch mock-DOM':''));
