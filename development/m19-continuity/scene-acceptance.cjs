// Actual native CPU 3D canvas plus exact R22c mission script in mock DOM.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path'),{createCanvas}=require('@napi-rs/canvas'),{performance:perf}=require('node:perf_hooks');
const asset=require('../m19-postbattle/asset.js'),{createPostbattleRenderer}=require('../m19-postbattle/renderer.js');
const surfaces={map:createCanvas(900,465),postbattleCanvas:createCanvas(900,465)};
const nodes=new Map(),noop=()=>{},node=(id)=>({textContent:'',style:{},classList:{toggle:noop},replaceChildren:noop,append:noop,setAttribute:noop,getContext:()=>surfaces[id]?.getContext('2d'),onclick:null,click(){this.onclick?.()}});
const document={getElementById:id=>{if(!nodes.has(id))nodes.set(id,node(id));return nodes.get(id)},querySelectorAll:()=>[],createElement:()=>node(''),activeElement:{tagName:'BODY'}};
const sandbox={document,window:{},performance:{now:()=>0},requestAnimationFrame:noop,addEventListener:noop,JSON,Math,Object,M19_3D_ASSET:asset,createPostbattleRenderer};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,'index.html'),'utf8').split('<script>')[1].split('</script>')[0],sandbox);
const t=sandbox.window.m19test,state=t.state;let count=0;const eq=(a,b)=>{assert.equal(a,b);count++},ok=a=>{assert.ok(a);count++};
let grid=.25,known=new Map();
function go(tx,ty){let p=state().pos,k=(x,y)=>x+','+y,start=[Math.round(p.x/grid),Math.round(p.y/grid)],end=[Math.round(tx/grid),Math.round(ty/grid)],q=[start],parent=new Map([[k(...start),null]]);
 function can(x,y){let h=k(x,y);if(!known.has(h))known.set(h,t.walkable(x*grid,y*grid));return known.get(h)}
 for(let i=0;i<q.length&&!parent.has(k(...end));i++){let [x,y]=q[i];for(let [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){let nx=x+dx,ny=y+dy,h=k(nx,ny);if(!parent.has(h)&&can(nx,ny)){parent.set(h,[x,y]);q.push([nx,ny])}}}
 ok(parent.has(k(...end)));let route=[],v=end;while(k(...v)!==k(...start)){route.push(v);v=parent.get(k(...v))}
 for(let [x,y] of route.reverse()){let p=state().pos;t.move(x*grid-p.x,y*grid-p.y)}}
function finish(){for(let i=0;i<40&&state().dialogue;i++)t.action();eq(state().dialogue,null)}
function advance(n){for(let i=0;i<n;i++)t.presenceTick(.05)}
function snap(name){if(process.env.M19_SAVE_PREVIEWS==='1')fs.writeFileSync(path.join(__dirname,name+'.png'),surfaces.postbattleCanvas.toBuffer('image/png'))}
eq(t.view3DState().available,false);eq(t.view3DState().active,false);t.action();finish();go(...t.positions.walter);t.action();finish();t.action();finish();for(let i=0;i<6;i++)t.warnStep();
t.encounterTick(60);for(let e of t.roster){go(e.x,e.y);t.action()}eq(state().stage,'combat');eq(t.protectionStatus().ready,false);advance(1000);eq(state().stage,'after');eq(t.protectionStatus().ready,true);go(-37.5,-30);advance(800);eq(t.view3DState().available,true);let prev=JSON.stringify(state());nodes.get('view3D').click();eq(t.view3DState().active,true);eq(JSON.stringify(state()),prev);snap('01-entry');
let start=state().pos;t.move(-.25,0);advance(1);ok(Math.abs(state().pos.x-(start.x-.25))<1e-6);eq(t.view3DState().active,true);
go(-38.5,-29.5);t.action();eq(state().dialogue.id,'postbattle');advance(10);vm.runInContext('paint()',sandbox);snap('02-eli');
prev=JSON.stringify(state());nodes.get('orbitLeft').click();eq(JSON.stringify(state()),prev);snap('03-orbit');
t.action();eq(state().dialogue.index,1);advance(5);vm.runInContext('paint()',sandbox);snap('04-jack');
ok(state().line.startsWith('Jack:'));let expected=state().dialogue.index;nodes.get('orbitRight').click();eq(state().dialogue.index,expected);
t.move(.15,0);advance(1);eq(t.view3DState().active,true);finish();eq(state().stage,'tag');eq(t.view3DState().active,false);eq(t.view3DState().available,false);
go(...t.positions.walter);t.action();eq(state().dialogue,null);for(let i=0;i<1500&&!t.workshopStatus().ready;i++)t.presenceTick(.05);eq(t.workshopStatus().ready,true);t.action();t.action();advance(10);eq(t.clueProgress(),1);eq(t.presenceState().actors.Eli.mode,'point');vm.runInContext('paint()',sandbox);ok(surfaces.map.getContext('2d').getImageData(450,230,1,1).data[3]>0);t.action();eq(state().cluePresented,true);
finish();eq(state().stage,'cross');let prop=t.tokenProps.find(p=>p.id==='H');go(prop.xy[0]+1,prop.xy[1]);eq(t.nearbyProp().id,prop.id);vm.runInContext('paint()',sandbox);let pixelsBefore=surfaces.map.getContext('2d').getImageData(426,222,25,25).data.toString();t.action();eq(t.contactState().kind,'pickup');t.powerTick(280);vm.runInContext('paint()',sandbox);let pixelsGrip=surfaces.map.getContext('2d').getImageData(426,222,25,25).data.toString();ok(pixelsGrip!==pixelsBefore);eq(state().terminal.found.length,0);t.powerTick(650);eq(state().terminal.found.includes(prop.id),true);vm.runInContext('paint()',sandbox);let pixelsAfter=surfaces.map.getContext('2d').getImageData(426,222,25,25).data.toString();ok(pixelsAfter!==pixelsGrip);t.powerTick(950);eq(t.powerBusy(),false);
t.death('Eli');eq(t.view3DState().active,false);t.restore();eq(t.view3DState().active,false);
const canvas=createCanvas(900,465),r=createPostbattleRenderer(asset,canvas.getContext('2d'));
let sample={stage:'after',pos:{x:-38.5,y:-29.5},dialogue:{id:'postbattle'},line:'Eli: What were those things?'};
let motion={jack:{heading:Math.PI,weight:0},time:1,actors:{Walter:{name:'Walter',pos:[-40.7,-30.8],heading:.4,mode:'listen'},Eli:{name:'Eli',pos:[-39.3,-30.8],heading:.4,mode:'speak'},'Worker A':{name:'Worker A',pos:[-41,-29],heading:0,mode:'idle'}}};
let times=[],triangles=[];
for(let pos of [[-38.5,-29.5],[-47.5,-35.5],[-33.5,-25.5]])for(let i=0;i<8;i++){
 sample.pos={x:pos[0],y:pos[1]};let before=perf.now(),result=r.render(sample,motion);times.push(perf.now()-before);triangles.push(result.triangles);ok(result.active);ok(result.triangles>0);ok(result.camera.eye[0]>=-7.66-1e-6&&result.camera.eye[0]<=6.66+1e-6);ok(result.camera.eye[1]>=-5.66-1e-6&&result.camera.eye[1]<=4.66+1e-6);r.turn(Math.PI/4);
}
eq(r.active({...sample,pos:{x:-32,y:-30}}),false);eq(r.active({...sample,failed:true}),false);
let audit={assertions:count,camera_cases:24,room_meshes:asset.room.length,body_parts:asset.body.length,triangles_per_frame_range:[Math.min(...triangles),Math.max(...triangles)],native_canvas_ms_range:[Math.min(...times),Math.max(...times)],scope:'actual CPU 3D mesh projection through native canvas, not browser/device benchmark; exact mission controls and dialogue state in mock DOM; no final skin, textures or sound verification'};
console.log('PASS',audit);
