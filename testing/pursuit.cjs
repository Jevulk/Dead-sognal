// Node unit tests of the actual inline prototype functions. Geometry and clock are controlled.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const test = require('node:test')
const html = fs.readFileSync(__dirname+'/../index.html','utf8')
function fixture(){
  const actor = html.match(/const bot=\{[^}]*\}/)
  const logic = html.match(/function updateBot\([\s\S]*?(?=function reload\()/)
  assert.ok(actor && logic,'Update fixture bindings when the actor module moves')
  const x = {px:0,pz:-23,gameTime:1,hp:100,visibleBetween:()=>true,botFree:()=>true,
    started:true,dead:false,panelMode:'',climb:false,armed:true,shotAt:0,ammo:8,
    yaw:0,aiming:true,walls:[],$:()=>({})}
  vm.runInNewContext(actor[0]+';this.unit=bot;'+logic[0],x)
  return x
}
test('TEST-DS-HUNT-02 | search only the last seen position, drop alert, reacquire',()=>{
  const x=fixture(), b=x.unit
  x.updateBot(.1)
  assert.equal(b.state,'pursuit')
  x.visibleBetween=()=>false
  x.px=3
  x.updateBot(.1)
  assert.equal(b.state,'search')
  assert.equal(b.lastX,0)
  for(let i=0;i<65;i++) x.updateBot(.1)
  assert.equal(b.state,'patrol')
  assert.equal(x.hp,100)
  x.visibleBetween=()=>true
  x.updateBot(.1)
  assert.equal(b.lastX,3)
  assert.equal(b.state,'attack')
})
for(const [part,pitch] of [['optic',.1],['weapon',0],['mobility',.2]]){
  test('TEST-DS-HUNT-03 | isolate '+part,()=>{
    const x=fixture(), b=x.unit
    x.pitch=pitch
    x.fire()
    x.gameTime++
    x.fire()
    assert.equal(b[part],0)
    assert.equal(b.active,true)
    assert.equal(b.hp,3)
    const z=b.z
    x.updateBot(.1)
    if(part==='mobility') assert.equal(b.z,z)
    if(part==='optic') assert.equal(b.state,'patrol')
    x.pz=b.z+3
    x.updateBot(.1)
    assert.equal(x.hp,part==='mobility'?92:100)
  })
}
