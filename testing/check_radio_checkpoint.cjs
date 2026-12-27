/* Independent focused logic regression against the actual prototype functions.
 * DOM, geometry visibility and input side effects are stubbed; not a browser test. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(process.argv[2] || path.join(__dirname,'..','index.html'),'utf8');
function extract(start,end) {
  const a=source.indexOf(start),b=source.indexOf(end,a+start.length);
  assert(a>=0&&b>a,'Prototype function boundary not found');
  return source.slice(a,b);
}
const checkpointFunctions=extract('function saveCheckpoint()','let shelterFound=false,shelterReady=false');
const useFunction=extract('function use()',' function launch()');
function fixture() {
  const dom={};
  const ctx=vm.createContext({
    checkpoint:null,px:12,pz:-65,py:0,yaw:0,pitch:0,bodyYaw:0,armed:true,
    ammo:6,reserve:12,parts:0,clue:true,power:false,cacheFound:false,salvage:0,
    shelterFound:false,shelterReady:false,found:false,bot:{active:true,x:0,z:0},
    pickups:[],shelter:{x:-3,z:-47},hp:100,dead:false,climb:null,floor:0,vy:0,
    nearby:null,panelMode:'',syncDepotGate(){},resetInputs(){},visibleBetween(){return true},
    $:id=>dom[id]??=( {hidden:false,textContent:''} )
  });
  vm.runInContext(checkpointFunctions+'\n'+useFunction,ctx);
  return {ctx,dom,run:code=>vm.runInContext(code,ctx)};
}
{
  const {ctx,dom,run}=fixture();
  run('saveCheckpoint();use()');
  assert.equal(ctx.found,false,'unpowered radio must not complete');
  assert.equal(ctx.checkpoint.found,false);
  assert.equal(dom.msg.textContent,'Radio locked: restore depot power first');
  run('power=true;saveCheckpoint();use()');
  assert.equal(ctx.found,true);
  assert.equal(ctx.checkpoint.found,true,'completed radio objective must commit to the recovery snapshot');
  assert.equal(dom.objective.textContent,'Radio recovered — demo objective complete');
  run('px=4;pz=-20;found=false;recover()');
  assert.equal(ctx.found,true,'completed radio objective must survive recovery');
  assert.equal(ctx.power,true);
  run('found=false;recover()');
  assert.equal(ctx.found,true,'repeated recovery must retain completion');
}
{
  const {ctx,run}=fixture();
  run('power=true;saveCheckpoint()');
  ctx.visibleBetween=()=>false;
  run('use()');
  assert.equal(ctx.found,false,'obstructed radio must not complete');
  assert.equal(ctx.checkpoint.found,false);
  ctx.visibleBetween=()=>true;
  run('use()');
  const committed=ctx.checkpoint;
  run('px=12.5;use()');
  assert.strictEqual(ctx.checkpoint,committed,'repeat use must not overwrite the committed checkpoint');
}
console.log('2 focused radio checkpoint scenarios passed (isolated game logic, not browser)');
