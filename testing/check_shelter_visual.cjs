/* Scoped BASE-REST-03 visual-state regression: actual prototype use/recovery and render object filter, with geometry/DOM stubs. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const source=fs.readFileSync(process.argv[2]||path.join(__dirname,'..','index.html'),'utf8');
const extract=(a,b)=>{const start=source.indexOf(a),end=source.indexOf(b,start+a.length);assert(start>=0&&end>start);return source.slice(start,end)};
const code=[extract('function saveCheckpoint()','let shelterFound=false,shelterReady=false'),extract('let shelterFound=false,shelterReady=false','function use()'),extract('function use()',' function launch()'),'function visibleObjects(){const polys=[];'+extract('for(let o of objects)if',';let pace')+';return polys}'].join('\n');
const dom={},objects=[];
const ctx=vm.createContext({checkpoint:null,px:-1.8,pz:-45.9,py:0,yaw:0,pitch:.12,bodyYaw:0,armed:false,ammo:0,reserve:0,parts:0,clue:false,power:false,cacheFound:false,salvage:0,found:false,bot:{active:false,salvaged:true,x:0,z:0},pickups:[],hp:30,dead:false,climb:null,floor:0,vy:0,nearby:null,panelMode:'',objects,depotGate:{},box(x,y,z,w,h,d,col){objects.push({x,y,z,w,h,d,col})},mesh(o,polys){polys.push({...o})},syncDepotGate(){},resetInputs(){},$:id=>dom[id]??={hidden:false,textContent:''}});
vm.runInContext(code,ctx);
const run=s=>vm.runInContext(s,ctx);
const snapshot=()=>JSON.parse(JSON.stringify(run('visibleObjects()')));
run('saveCheckpoint()');const before=snapshot();
run('use()');assert.deepEqual(snapshot(),before,'failure cannot visibly restore shelter');
run('salvage=2;use()');const after=snapshot();
assert.equal(after.length,before.length+1,'successful component repair must visibly install one model');
assert.equal(ctx.salvage,1);assert.equal(ctx.hp,100);
run('use()');assert.deepEqual(snapshot(),after);assert.equal(ctx.salvage,1);
run('shelterReady=false;recover()');assert.deepEqual(snapshot(),after,'recovery must render committed repair state');
console.log('4 scoped shelter visual-state scenarios passed (actual render filter and repair/recovery logic, stubbed geometry)');
