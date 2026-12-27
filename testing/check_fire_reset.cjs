/* Focused independent test of actual prototype fire gesture and input reset functions.
   DOM and weapon effects are stubbed; browser/device behavior is tested separately. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const source=fs.readFileSync(process.argv[2]||path.join(__dirname,'..','index.html'),'utf8');
const extract=(a,b)=>{let start=source.indexOf(a),end=source.indexOf(b,start+a.length);assert(start>=0&&end>start);return source.slice(start,end)};
const functions=[
 extract('function resetInputs()',"document.addEventListener('visibilitychange'"),
 extract('function stopFire()','function startAim()'),
 extract("$('fire').onpointerdown=e=>","$('bag').onpointerdown=e=>")
].join('\n');
function fixture(){
 let now=1000,shots=0,reloads=0;
 const dom={};
 const ctx=vm.createContext({fireId:null,fireX:0,fireY:0,fireLastY:0,fireDown:0,fireHeld:false,fireDragged:false,fireTap:-1000,aiming:false,armed:true,dead:false,panelMode:'',running:false,lid:null,runId:null,packId:null,pendingTap:-1,runDouble:false,keys:{w:true},clearStick(){},fire(){shots++},reload(){reloads++},startAim(){},dragAim(){},performance:{now:()=>now},$:id=>dom[id]??={setAttribute(){},setPointerCapture(){},hidden:false}});
 vm.runInContext(functions,ctx);
 const event=id=>({pointerId:id,clientX:0,clientY:0,preventDefault(){},currentTarget:dom.fire});
 const tap=(id,time)=>{now=time;dom.fire.onpointerdown(event(id));now=time+10;dom.fire.onpointerup(event(id))};
 return {ctx,tap,reset:()=>vm.runInContext('resetInputs()',ctx),counts:()=>({shots,reloads})};
}
{
 const f=fixture();f.tap(1,1000);f.reset();f.tap(2,1100);
 assert.deepEqual(f.counts(),{shots:2,reloads:0},'first tap after reset must not inherit a previous reload gesture');
}
{
 const f=fixture();f.tap(1,1000);f.tap(2,1100);
 assert.deepEqual(f.counts(),{shots:1,reloads:1},'ordinary uninterrupted double-tap reload must remain available');
}
{
 const f=fixture();f.tap(1,1000);f.reset();f.tap(2,1100);f.tap(3,1200);
 assert.deepEqual(f.counts(),{shots:2,reloads:1},'a new intentional double-tap after reset must work normally');
}
console.log('3 focused fire gesture reset scenarios passed (isolated actual input handlers)');
