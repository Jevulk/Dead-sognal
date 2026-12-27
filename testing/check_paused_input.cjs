/* Independent actual input-handler check; stubbed DOM/geometry, not hardware input. */
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const source=fs.readFileSync(process.argv[2]||path.join(__dirname,'..','index.html'),'utf8');
function extract(a,b){const start=source.indexOf(a),end=source.indexOf(b,start+a.length);assert(start>=0&&end>start);return source.slice(start,end)}
const code=[
 extract('function stick(e)','function clearStick()'),extract('function clearStick()','function reset(e)'),
 extract("let lid=null,lx,ly;","let runId=null"),
 extract("$('run').onpointerdown=e=>","$('use').onpointerdown"),
 extract("addEventListener('keydown'","addEventListener('blur'"),
 extract("function bindTap(id,fn)","let fireX="),
 extract("bindTap('closepanel',",'function jump()')
].join('\n');
const dom={},handlers={};
const ctx=vm.createContext({started:true,panelMode:'bag',dead:false,sid:null,joyX:0,joyY:0,vx:0,vz:0,yaw:0,pitch:0,climb:null,py:0,floor:0,crouched:false,runId:null,runDouble:false,runDown:0,pendingTap:-1,running:false,keys:{},performance:{now:()=>1000},jump(){},use(){},fire(){},reload(){},resetInputs(){ctx.sid=null;ctx.runId=null;Object.keys(ctx.keys).forEach(k=>ctx.keys[k]=false)},addEventListener:(name,fn)=>handlers[name]=fn,$:id=>dom[id]??={hidden:false,style:{},setPointerCapture(){},setAttribute(){},getBoundingClientRect(){return {left:0,top:0,width:80,height:80}}}});
vm.runInContext(code,ctx);
const e=id=>({pointerId:id,clientX:80,clientY:40,buttons:1,preventDefault(){},currentTarget:dom.stick});
const key=k=>handlers.keydown({key:k,code:k,repeat:false});
const snapshot=()=>({sid:ctx.sid,lid:vm.runInContext('lid',ctx),run:ctx.runId,crouch:ctx.crouched,w:!!ctx.keys.w,yaw:ctx.yaw});
const idle={sid:null,lid:null,run:null,crouch:false,w:false,yaw:0};
function attempt(){key('w');key('c');dom.stick.onpointerdown(e(1));dom.look.onpointerdown(e(2));dom.look.onpointermove({...e(2),clientX:100});dom.run.onpointerdown(e(3));}
attempt();assert.deepEqual(snapshot(),idle,'paused gameplay input must not latch or change stance/camera');
dom.closepanel.onclick({detail:0});assert.equal(ctx.panelMode,'');assert.deepEqual(snapshot(),idle);
ctx.started=false;attempt();assert.deepEqual(snapshot(),idle,'start screen must not take gameplay input');
ctx.started=true;ctx.dead=true;attempt();assert.deepEqual(snapshot(),idle,'incapacitated state must not take gameplay input');
ctx.dead=false;attempt();
assert.deepEqual(snapshot(),{sid:1,lid:2,run:3,crouch:true,w:true,yaw:.06},'fresh gameplay inputs still work after panel closes');
handlers.keyup({key:'w'});assert.equal(ctx.keys.w,false);
console.log('4 input state scenarios passed (paused, prelaunch, downed, active; isolated actual handlers)');
