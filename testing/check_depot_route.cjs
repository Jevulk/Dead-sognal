/* BASE-TRV-02 scoped prototype geometry audit using actual world construction, collision, gate and radio visibility. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const src=fs.readFileSync(process.argv[2]||path.join(__dirname,'..','index.html'),'utf8');
function extract(a,b){const i=src.indexOf(a),j=src.indexOf(b,i+a.length);assert(i>=0&&j>i);return src.slice(i,j)}
const code=[extract('function rand()','function resize()'),extract('const routes=','let cam,'),extract('function syncDepotGate()','function escapeOverlap()'),extract('function visibleBetween(','function botFree(')].join('\n');
const ctx=vm.createContext({objects:[],walls:[],seed:17,plowedRoads:false,power:false,px:0,pz:8,py:0});
vm.runInContext(code,ctx);
const state=vm.runInContext('({objects,walls,depotGate, routes, blocked, syncDepotGate, visibleBetween})',ctx);
const {objects,walls,depotGate,routes,blocked,syncDepotGate,visibleBetween}=state;
const hits=(x,z)=>{ctx.px=x;ctx.pz=z;return blocked(x,z)};
const key=(x,z)=>x+','+z;
// BFS ground movement only, cardinal half-metre steps invoking actual movement collision from each prior cell.
// Does not model vaulting, jumping, AI, camera physics or narrative transitions.
function flood(sx,sz){
 const step=.5;let queue=[[sx,sz]],seen=new Set([key(sx,sz)]),parent=new Map();
 for(let i=0;i<queue.length;i++){
  const [x,z]=queue[i];ctx.px=x;ctx.pz=z;
  for(const [dx,dz] of [[step,0],[-step,0],[0,step],[0,-step]]){
   const nx=x+dx,nz=z+dz,k=key(nx,nz);if(seen.has(k)||blocked(nx,nz))continue;
   seen.add(k);parent.set(k,key(x,z));queue.push([nx,nz]);
  }
 }
 return {queue,seen,can:x=>queue.some(x),path:(x,z)=>{let k=key(x,z);if(!seen.has(k))return null;let out=[];while(k){out.push(k.split(',').map(Number));k=parent.get(k)}return out.reverse();}};
}
const locked=flood(0,8);
const cabinet=locked.can(([x,z])=>Math.hypot(x-2,z+28)<2);
const gateFront=locked.seen.has(key(12,-59));
const radioCondition=([x,z])=>Math.hypot(x-12,z+65)<2&&visibleBetween(x,z,12,-65);
const lockedRadio=locked.can(radioCondition);
ctx.power=true;syncDepotGate();
const open=flood(0,8),radio=open.can(radioCondition),radioCell=open.queue.find(radioCondition),route=radioCell?open.path(...radioCell):null;
const geometricWalls=walls.filter(w=>objects.some(o=>['x','z','y','w','d','h'].every(k=>o[k]===w[k]))).length;
const openWalls=walls.length;ctx.power=false;syncDepotGate();const restored=flood(0,8);
const invisibleEdges=[[-45,10,-45.5,10],[45,10,45.5,10],[0,22,0,22.5],[0,-120,0,-120.5]].map(([x,z,nx,nz])=>{
 ctx.px=x;ctx.pz=z;return {edge:[x,z],blocked:blocked(nx,nz),physical: walls.some(w=>Math.abs(nx-w.x)<w.w/2+.48&&Math.abs(nz-w.z)<w.d/2+.48)};
});
const results={cabinet,gateFront,lockedRadio,radio,restoredRadio:restored.can(radioCondition),openWalls,geometricWalls,routeSteps:route?.length??0,radioCell,invisibleEdges,contextualRoutes:routes.map(r=>r.kind)};
console.log(JSON.stringify(results,null,2));
assert(cabinet,'power cabinet must be reachable on foot');assert(gateFront,'locked gate front reachable');assert(!lockedRadio,'no ground route to radio with gate locked');assert(radio,'powered gate permits ground route to radio');assert(!restored.can(radioCondition),'restored locked gate must block again');
assert.equal(openWalls,geometricWalls,'each active solid wall has matching rendered geometry');
