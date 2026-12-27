const {test,expect}=require('@playwright/test');
const fs=require('node:fs');
test.beforeEach(async({page})=>{const errors=[];page.on('pageerror',e=>errors.push(e.message));await page.goto('/index.html');await page.locator('#play').tap();await expect(page.locator('#start')).toBeHidden();await page.evaluate(()=>{window.__testErrors=[];window.addEventListener('error',e=>window.__testErrors.push(e.message))});page.testErrors=errors;});
test.afterEach(async({page})=>{expect(page.testErrors).toEqual([]);expect(await page.evaluate(()=>window.__testErrors)).toEqual([])});
test('mobile controls fit and selection is disabled',async({page},info)=>{for(const id of ['stick','run','use','bag']){const b=await page.locator('#'+id).boundingBox();const v=page.viewportSize();expect(b.x).toBeGreaterThanOrEqual(0);expect(b.y).toBeGreaterThanOrEqual(0);expect(b.x+b.width).toBeLessThanOrEqual(v.width+1);expect(b.y+b.height).toBeLessThanOrEqual(v.height+1)}expect(await page.locator('#stick').evaluate(e=>(getComputedStyle(e).getPropertyValue('user-select')||getComputedStyle(e).getPropertyValue('-webkit-user-select')))).toBe('none');await page.screenshot({path:info.outputPath('gameplay.png')})});
test('joystick moves and releases without drift',async({page})=>{const before=await page.evaluate(()=>({px,pz}));const b=await page.locator('#stick').boundingBox();await page.mouse.move(b.x+b.width/2,b.y+b.height/2-38);await page.mouse.down();await page.waitForTimeout(500);await page.mouse.up();const after=await page.evaluate(()=>({px,pz}));expect(Math.hypot(after.px-before.px,after.pz-before.pz)).toBeGreaterThan(.15);await page.waitForTimeout(350);expect(await page.evaluate(()=>({px,pz}))).toEqual(after)});
test('ladder pause reverse and resume',async({page})=>{await page.evaluate(()=>{px=0;pz=-7.4;py=floor=0;yaw=0;keys.w=true});await expect.poll(()=>page.evaluate(()=>!!climb?.ladder)).toBe(true);await expect.poll(()=>page.evaluate(()=>climb?.t||0),{timeout:10000}).toBeGreaterThan(.35);await page.evaluate(()=>keys.w=false);const y=await page.evaluate(()=>py);await page.waitForTimeout(250);expect(await page.evaluate(()=>py)).toBe(y);await page.evaluate(()=>keys.s=true);await expect.poll(()=>page.evaluate(()=>py)).toBeLessThan(y);await page.evaluate(()=>{keys.s=false;keys.w=true;window.__ladderCompleted=false;function observe(){if(!climb&&Math.abs(py-2.2)<.01){keys.w=false;window.__ladderCompleted=true}else requestAnimationFrame(observe)}requestAnimationFrame(observe)});await expect.poll(()=>page.evaluate(()=>window.__ladderCompleted),{timeout:10000}).toBe(true)});
test('inventory puzzle checkpoint and map',async({page})=>{const result=await page.evaluate(()=>{function at(x,z){px=x;pz=z;py=floor=0;nearby=null;use()}at(2,5);at(2,-22);at(-2,-25);at(2,-28);at(2,-28);at(12,-65);const completed=found;openPanel('map');const map=panelMode==='map';recover();return {completed,map,power,parts,armed,hp}});expect(result).toEqual({completed:true,map:true,power:true,parts:0,armed:true,hp:100})});
test('render performance sample',async({page},info)=>{const metrics=await page.evaluate(()=>new Promise(resolve=>{let start=performance.now(),frames=0;function next(t){frames++;if(t-start>=1500)resolve({frames,elapsedMs:t-start,fps:frames*1000/(t-start),webgl:!!depthGL});else requestAnimationFrame(next)}requestAnimationFrame(next)}));expect(metrics.frames).toBeGreaterThan(0);await info.attach('performance',{body:JSON.stringify(metrics),contentType:'application/json'});await page.screenshot({path:info.outputPath('render.png')})});

test('depot gate blocks entry until powered and restores on checkpoint recovery',async({page})=>{const result=await page.evaluate(()=>{px=12;pz=-59;py=floor=0;const closed=blocked(12,-60);const before=walls.includes(depotGate.wall);power=true;syncDepotGate();const open=!blocked(12,-60);const removed=!walls.includes(depotGate.wall);recover();return {closed,before,open,removed,restored:walls.includes(depotGate.wall),power}});expect(result).toEqual({closed:true,before:true,open:true,removed:true,restored:true,power:false})});

test('cache reward once',async({page})=>{const r=await page.evaluate(()=>{px=0;pz=-10;py=floor=2.2;cacheFound=false;reserve=10;use();const first=reserve;use();return [first,reserve,cacheFound]});expect(r).toEqual([16,16,true])});
test('cache reward feedback',async({page})=>{const r=await page.evaluate(()=>{px=0;pz=-10;py=floor=2.2;cacheFound=false;use();return document.getElementById('msg').textContent});expect(r).toContain('6 rounds')});

test('cache checkpoint preserves reward',async({page})=>{const r=await page.evaluate(()=>{px=0;pz=-10;py=floor=2.2;cacheFound=false;reserve=10;use();reserve=0;cacheFound=false;recover();return [reserve,cacheFound]});expect(r).toEqual([16,true])});
test('cache reward requires elevation',async({page})=>{const r=await page.evaluate(()=>{px=0;pz=-10;py=floor=0;cacheFound=false;reserve=10;use();return [reserve,cacheFound]});expect(r).toEqual([10,false])});

test('map reveals shelter only after discovery',async({page})=>{const r=await page.evaluate(()=>{shelterFound=false;openPanel('map');const before=document.getElementById('paneltext').textContent;shelterFound=true;shelterReady=false;openPanel('map');const after=document.getElementById('paneltext').textContent;return [before,after]});expect(r[0]).not.toContain('Shelter:');expect(r[1]).toContain('Shelter: needs repair')});

test('restored shelter map status',async({page})=>{const r=await page.evaluate(()=>{shelterFound=true;shelterReady=true;openPanel('map');return document.getElementById('paneltext').textContent});expect(r).toContain('Shelter: restored')});

test('shelter marker respects discovery',async({page})=>{const r=await page.evaluate(()=>{const c=document.getElementById('mapcanvas').getContext('2d');shelterFound=false;openPanel('map');const a=Array.from(c.getImageData(293,135,1,1).data);shelterFound=true;openPanel('map');const b=Array.from(c.getImageData(293,135,1,1).data);return [a,b]});expect(r[0]).not.toEqual(r[1])});

test('machine salvage reward cannot repeat',async({page})=>{const r=await page.evaluate(()=>{px=bot.x;pz=bot.z;py=floor=0;bot.active=false;bot.salvaged=false;reserve=10;salvage=0;use();use();return [reserve,salvage]});expect(r).toEqual([16,1])});

test('shelter repair consumes one component only',async({page})=>{const r=await page.evaluate(()=>{px=shelter.x;pz=shelter.z;py=floor=0;shelterReady=false;salvage=2;hp=30;use();use();return [salvage,hp,shelterReady]});expect(r).toEqual([1,100,true])});

test('machine salvage persists after recovery',async({page})=>{const r=await page.evaluate(()=>{px=bot.x;pz=bot.z;py=floor=0;bot.active=false;bot.salvaged=false;reserve=10;salvage=0;use();reserve=0;salvage=0;bot.salvaged=false;recover();return [reserve,salvage,bot.salvaged]});expect(r).toEqual([16,1,true])});

test('shelter requires component',async({page})=>{const r=await page.evaluate(()=>{px=shelter.x;pz=shelter.z;py=floor=0;shelterReady=false;salvage=0;hp=30;use();return [salvage,hp,shelterReady,shelterFound]});expect(r).toEqual([0,30,false,true])});

test('shelter restoration persists',async({page})=>{const r=await page.evaluate(()=>{px=shelter.x;pz=shelter.z;py=floor=0;shelterReady=false;salvage=2;use();shelterReady=false;shelterFound=false;salvage=9;recover();return [salvage,shelterReady,shelterFound]});expect(r).toEqual([1,true,true])});

test('restored shelter heals without consuming component',async({page})=>{const r=await page.evaluate(()=>{px=shelter.x;pz=shelter.z;py=floor=0;shelterReady=true;salvage=2;hp=30;use();return [salvage,hp]});expect(r).toEqual([2,100])});

test('BASE-TRV-01-DOWN full contextual ladder descent',async({page})=>{await page.evaluate(()=>{px=0;pz=-10;py=floor=2.2;yaw=Math.PI;vx=vz=vy=0;keys.w=true;window.__descentCompleted=false;function observe(){if(!climb&&Math.abs(py)<.01&&Math.abs(pz+8)<.7){keys.w=false;window.__descentCompleted=true}else requestAnimationFrame(observe)}requestAnimationFrame(observe)});await expect.poll(()=>page.evaluate(()=>!!climb?.ladder)).toBe(true);await expect.poll(()=>page.evaluate(()=>window.__descentCompleted),{timeout:10000}).toBe(true);expect(await page.evaluate(()=>({climbing:!!climb,height:py}))).toEqual({climbing:false,height:0})});

test('BASE-MAP-01 undiscovered shelter has no marker or hint',async({page})=>{const r=await page.evaluate(()=>{visited.clear();px=0;pz=0;shelterFound=false;openPanel('map');const c=$('mapcanvas').getContext('2d');const before={text:$('paneltext').textContent,pixel:Array.from(c.getImageData(293,135,1,1).data)};shelterFound=true;openPanel('map');return {before,after:{text:$('paneltext').textContent,pixel:Array.from(c.getImageData(293,135,1,1).data)}}});expect(r.before.text).not.toMatch(/shelter|settlement|undiscovered|\d+\s*\/\s*\d+/i);expect(r.before.pixel[3]).toBe(0);expect(r.after.text).toContain('Shelter:');expect(r.after.pixel[3]).toBe(255)});
test('BASE-SAVE-02 discovery survives recovery without granting repair',async({page})=>{const r=await page.evaluate(()=>{shelterFound=false;shelterReady=false;saveCheckpoint();shelterFound=true;visited.add('7,-9');recover();openPanel('map');return {discovered:shelterFound,repaired:shelterReady,visited:visited.has('7,-9'),text:$('paneltext').textContent}});expect(r).toEqual({discovered:true,repaired:false,visited:true,text:'Only explored ground is marked. You are the blue dot. | Shelter: needs repair'})});
test('BASE-SAVE-02 recovery does not reveal unknown shelter',async({page})=>{const r=await page.evaluate(()=>{shelterFound=false;shelterReady=false;saveCheckpoint();recover();openPanel('map');return {discovered:shelterFound,text:$('paneltext').textContent}});expect(r.discovered).toBe(false);expect(r.text).not.toContain('Shelter:')});

test('TEST-DS-REFUGE-02 | family search survives radio completion without spoilers',async({page})=>{
  const result=await page.evaluate(()=>{
    const intro=$('start').textContent;
    power=false;found=false;shelterFound=false;openPanel('pack');
    const first=$('paneltext').textContent;
    panelMode='';power=true;found=true;openPanel('pack');
    return [intro,first,$('paneltext').textContent]
  });
  expect(result[0]).toContain('Jack Mercer');
  expect(result[1]).toContain('Find Claire and Emma');
  expect(result[2]).toContain('still missing');
  expect(result.join(' ')).not.toMatch(/Refuge|Ascended|ORIGIN|Dominion/i);
});
test('TEST-DS-REFUGE-03 | local aid follows discovery and checkpoint',async({page})=>{
  const goals=await page.evaluate(()=>{
    shelterFound=shelterReady=false;const before=storyGoal();
    px=shelter.x;pz=shelter.z;py=floor=0;salvage=0;use();const need=storyGoal();
    salvage=1;use();shelterReady=false;recover();return [before,need,storyGoal(),salvage]
  });
  expect(goals[0]).not.toContain('shelter');
  expect(goals[1]).toContain('Help evacuees');
  expect(goals[2]).toContain('safe for evacuees');
  expect(goals[3]).toBe(0);
});


test('regional map uses shared coordinates without revealing future locations',async({page})=>{
 const response=await page.request.get('/development/ashford_geography.json');expect(response.ok()).toBeTruthy();const g=await response.json();
 await page.evaluate(()=>{openPanel('map');window.__regionalLabels=[];const c=document.getElementById('regionalcanvas').getContext('2d');const original=c.fillText.bind(c);c.fillText=(label,x,y)=>{window.__regionalLabels.push([label,x,y]);original(label,x,y)}});
 await page.locator('#regionalmap').click();await expect(page.locator('#regionalcanvas')).toBeVisible();await expect(page.locator('#mapcanvas')).toBeHidden();
 const sf=Math.min(550/g.canvas[0],300/g.canvas[1]);expect(await page.evaluate(()=>window.__regionalLabels)).toEqual([['Brookhaven',(550-g.canvas[0]*sf)/2+g.coordinates.Brookhaven[0]*sf+9,(300-g.canvas[1]*sf)/2+g.coordinates.Brookhaven[1]*sf]]);
 await page.locator('#regionalmap').click();await expect(page.locator('#mapcanvas')).toBeVisible();await expect(page.locator('#regionalcanvas')).toBeHidden();
});
test('regional map failure preserves local exploration',async({page})=>{
 await page.route('**/development/ashford_geography.json',route=>route.abort());await page.evaluate(()=>openPanel('map'));await page.locator('#regionalmap').click();
 await expect(page.locator('#regionalstatus')).toContainText('Regional map unavailable');await expect(page.locator('#mapcanvas')).toBeVisible();await expect(page.locator('#regionalcanvas')).toBeHidden();
});
test('existing private atlas is the sole atlas and recovered coordinates are shared',async({page})=>{
 const response=await page.request.get('/development/ashford_geography.json');const g=await response.json();
 await page.goto('/development/campaign_atlas_reconciliation.html');await page.evaluate(()=>{window.__testErrors=[];window.addEventListener('error',e=>window.__testErrors.push(e.message))});await expect(page.locator('#atlas')).toHaveAttribute('href','https://dead-signal-command-center.sure-plum-5908.chatgpt.site/Atlas-137.html');
 expect(g.canvas).toEqual([780,520]);expect(g.coordinates.Brookhaven).toEqual(g.atlas.pins.Brook.slice(0,2));
 expect(g.coordinates['Hawthorne Dam']).toEqual(g.atlas.pins.Dam.slice(0,2));
 expect(Object.keys(g.atlas.pins)).toHaveLength(33);
 expect(g.approvedRouteTopology.find(r=>r.mission===17).pins).toEqual(['Fort','Rail','Interchange','Forest','Interchange','Rail']);
 expect(g.approvedRouteTopology.find(r=>r.mission===18).pins).toEqual(['Home','Rail','Interchange','Cedar','Brook']);
 const image=await page.request.get('/development/atlas-art/valley.webp');expect(image.ok()).toBeTruthy();
});

test('active machine cannot be salvaged',async({page})=>{const r=await page.evaluate(()=>{px=bot.x;pz=bot.z;py=floor=0;bot.active=true;bot.salvaged=false;reserve=10;salvage=0;use();return [reserve,salvage,bot.salvaged]});expect(r).toEqual([10,0,false])});

// Scoped prototype evidence only: not campaign-level DS-PLAY-06 acceptance.
test('TEST-DS-PLAY-06-PROTOTYPE committed checkpoint snapshot survives repeated recovery',async({page})=>{
 const r=await page.evaluate(()=>{
  armed=true;ammo=4;reserve=18;parts=2;salvage=3;clue=true;cacheFound=true;shelterFound=true;shelterReady=true;found=true;
  saveCheckpoint();
  const snapshot=()=>({armed,ammo,reserve,parts,salvage,clue,cacheFound,shelterFound,shelterReady,found});
  const committed=snapshot();
  armed=false;ammo=0;reserve=0;parts=0;salvage=0;clue=false;cacheFound=false;shelterReady=false;found=false;
  recover();const first=snapshot();
  reserve=99;salvage=99;recover();const second=snapshot();
  return {committed,first,second};
 });
 expect(r.first).toEqual(r.committed);expect(r.second).toEqual(r.committed);
});

// Prototype-only completed objective persistence: not full campaign save coverage.
test('TEST-DS-PLAY-06-RADIO completed radio objective persists without repeat checkpoint',async({page})=>{
 const r=await page.evaluate(()=>{
  px=12;pz=-65;py=floor=0;nearby=null;power=false;found=false;saveCheckpoint();
  use();const locked={found,committed:checkpoint.found,message:$('msg').textContent};
  power=true;syncDepotGate();saveCheckpoint();use();
  const completed={found,committed:checkpoint.found,power,objective:$('objective').textContent};
  const firstCheckpoint=checkpoint;
  px=12;use();const sameCheckpoint=checkpoint===firstCheckpoint;const repeatedMessage=$('msg').textContent;
  px=4;pz=-20;found=false;recover();const first={found,power,story:storyGoal()};
  found=false;recover();const second={found,power,story:storyGoal()};
  return {locked,completed,sameCheckpoint,repeatedMessage,first,second};
 });
 expect(r.locked).toEqual({found:false,committed:false,message:'Radio locked: restore depot power first'});
 expect(r.completed).toEqual({found:true,committed:true,power:true,objective:'Radio recovered — demo objective complete'});
 expect(r.sameCheckpoint).toBe(true);
 expect(r.repeatedMessage).toBe('Claire? Emma? All I hear is static.');
 expect(r.first).toEqual({found:true,power:true,story:'Radio recovered. Claire and Emma are still missing.'});
 expect(r.second).toEqual(r.first);
 await expect(page.locator('#objective')).toHaveText('Radio recovered — demo objective complete');
});

// Existing touch gesture behavior: panel reset must discard pre-panel tap history.
test('fire tap after input reset is fresh and uninterrupted double tap still reloads',async({page})=>{
 const result=await page.evaluate(()=>{
  armed=true;ammo=4;reserve=12;dead=false;climb=null;bot.active=false;gameTime=100;shotAt=-1000;resetInputs();
  const tap=id=>{
   const event={pointerId:id,clientX:0,clientY:0,preventDefault(){},currentTarget:{setPointerCapture(){}}};
   $('fire').onpointerdown(event);$('fire').onpointerup(event);
  };
  tap(1);const first=[ammo,reserve];
  openPanel('bag');$('closepanel').onclick({detail:0});
  const resetState={fireId,aiming,fireTap};
  gameTime=101;tap(2);const afterReset=[ammo,reserve];
  gameTime=102;tap(3);const doubleTap=[ammo,reserve];
  return {first,resetState,afterReset,doubleTap};
 });
 expect(result.first).toEqual([3,12]);
 expect(result.resetState).toEqual({fireId:null,aiming:false,fireTap:-1000});
 expect(result.afterReset).toEqual([2,12]);
 expect(result.doubleTap).toEqual([6,8]);
});

// A downed player cannot dismiss the only recovery action; normal panel close resumes after recovery.
test('checkpoint recovery remains available until Jack recovers',async({page})=>{
 const state=await page.evaluate(()=>{
  saveCheckpoint();hp=8;gameTime=100;
  Object.assign(bot,{active:true,x:px,z:pz,optic:2,weapon:2,attack:0});
  updateBot(0);
  const down={dead,hp,mode:panelMode};
  $('closepanel').onclick({detail:0});
  const attemptedClose={mode:panelMode,hidden:$('panel').hidden};
  openPanel('map');
  return {down,attemptedClose,mode:panelMode};
 });
 expect(state).toEqual({down:{dead:true,hp:0,mode:'bag'},attemptedClose:{mode:'bag',hidden:false},mode:'bag'});
 await expect(page.locator('#panel')).toBeVisible();
 await expect(page.locator('#closepanel')).toBeHidden();
 await expect(page.locator('#retry')).toBeVisible();
 await page.locator('#retry').tap();
 await expect(page.locator('#panel')).toBeHidden();
 expect(await page.evaluate(()=>({dead,hp,panelMode}))).toEqual({dead:false,hp:100,panelMode:''});
 await page.evaluate(()=>openPanel('bag'));
 await expect(page.locator('#closepanel')).toBeVisible();
 await page.locator('#closepanel').tap();
 await expect(page.locator('#panel')).toBeHidden();
});

// Paused controls must not queue locomotion, camera movement or crouch.
test('paused gameplay input is ignored and fresh active input still works',async({page})=>{
 const result=await page.evaluate(()=>{
  resetInputs();crouched=false;const startYaw=yaw;openPanel('bag');
  const key=(k,type='keydown')=>window.dispatchEvent(new KeyboardEvent(type,{key:k,code:k}));
  const event=id=>({pointerId:id,clientX:40,clientY:40,buttons:1,preventDefault(){},currentTarget:{setPointerCapture(){}}});
  const attempt=()=>{
   key('w');key('c');
   $('stick').onpointerdown(event(1));$('look').onpointerdown(event(2));
   $('look').onpointermove({...event(2),clientX:60});$('run').onpointerdown(event(3));
  };
  const snapshot=()=>({sid,lid,runId,crouched,w:!!keys.w,yawChanged:yaw!==startYaw});
  attempt();const paused=snapshot();
  $('closepanel').onclick({detail:0});const closed=snapshot();
  attempt();const active=snapshot();
  key('w','keyup');const released=!keys.w;resetInputs();
  return {paused,closed,active,released};
 });
 const idle={sid:null,lid:null,runId:null,crouched:false,w:false,yawChanged:false};
 expect(result.paused).toEqual(idle);expect(result.closed).toEqual(idle);
 expect(result.active).toEqual({sid:1,lid:2,runId:3,crouched:true,w:true,yawChanged:true});
 expect(result.released).toBe(true);
});

// BASE-REST-03: visible, checkpoint-derived physical repair of the prototype shelter.
test('BASE-REST-03 prototype shelter visibly installs component and persists on recovery',async({page},info)=>{
 const r=await page.evaluate(()=>{
  resetInputs();armed=false;bot.active=false;bot.salvaged=true;
  px=shelter.x+1.2;pz=shelter.z+1.1;py=floor=0;yaw=bodyYaw=0;pitch=.12;
  stance=gait=landing=0;crouched=false;climb=null;hp=30;shelterReady=false;salvage=0;
  const visual=()=>{
   const rendered=[];const original=mesh;
   mesh=(o,polys)=>{if(o===shelterRepairPanel)rendered.push(o);return original(o,polys)};
   try{render()}finally{mesh=original}
   let pixels;
   if(depthGL&&!depthGL.isContextLost()){pixels=new Uint8Array(W*H*4);depthGL.readPixels(0,0,W,H,depthGL.RGBA,depthGL.UNSIGNED_BYTE,pixels)}
   else pixels=ctx.getImageData(0,0,W,H).data;
   let hash=2166136261;for(let i=0;i<pixels.length;i++)hash=Math.imul(hash^pixels[i],16777619)>>>0;
   return {models:rendered.length,hash};
  };
  saveCheckpoint();const before=visual();use();const failed=visual();
  salvage=2;use();const repaired=visual();const restored={salvage,hp,ready:shelterReady};
  use();const repeat=visual();shelterReady=false;recover();const recovered=visual();
  return {before,failed,repaired,restored,repeat,recovered};
 });
 expect(r.before.models).toBe(0);expect(r.failed).toEqual(r.before);
 expect(r.repaired.models).toBe(1);expect(r.repaired.hash).not.toBe(r.before.hash);
 expect(r.restored).toEqual({salvage:1,hp:100,ready:true});
 expect(r.repeat).toEqual(r.repaired);expect(r.recovered).toEqual(r.repaired);
 await info.attach('shelter-visual-evidence',{body:JSON.stringify(r),contentType:'application/json'});
});

// Scope: actual existing prototype gate geometry and committed power; no world-boundary or campaign claim.
test('BASE-TRV-02 depot restoration removes rendered obstruction and persists',async({page},info)=>{
 const r=await page.evaluate(()=>{
  // Fixture-only: stop continuous frame submission and use a small framebuffer for
  // three explicit real renders. This tests geometry selection, not frame rate.
  // Prevent headless WebKit's software rendering queue from stalling context teardown.
  window.requestAnimationFrame=()=>0;
  W=canvas.width=320;H=canvas.height=180;
  resetInputs();armed=false;bot.active=false;bot.salvaged=true;clue=true;parts=1;power=false;syncDepotGate();
  stance=gait=landing=0;crouched=false;climb=null;py=floor=0;yaw=bodyYaw=0;pitch=.12;
  const atGate=()=>{px=11;pz=-57.9;py=floor=0;yaw=bodyYaw=0;pitch=.12};
  const check=()=>{
   let drawn=0;const original=mesh;mesh=(o,polys)=>{if(o===depotGate.model)drawn++;return original(o,polys)};
   try{render()}finally{mesh=original}
   return {drawn,solid:walls.includes(depotGate.wall),power,blocked:blocked(12,-60)};
  };
  atGate();saveCheckpoint();const locked=check();
  px=2;pz=-28;py=floor=0;use();const committed={power,parts,checkpoint:checkpoint.power};
  atGate();const opened=check();power=false;syncDepotGate();recover();
  atGate();const recovered=check();
  return {locked,committed,opened,recovered};
 });
 expect(r.locked).toEqual({drawn:1,solid:true,power:false,blocked:true});
 expect(r.committed).toEqual({power:true,parts:0,checkpoint:true});
 expect(r.opened).toEqual({drawn:0,solid:false,power:true,blocked:false});
 expect(r.recovered).toEqual(r.opened);
 await info.attach('depot-route-render-evidence',{body:JSON.stringify(r),contentType:'application/json'});
});

// BASE-REST-01 prototype only: component collected before shelter discovery is usable without repeated salvage.
test('BASE-REST-01 precollected machine component repairs newly discovered shelter',async({page})=>{
 const r=await page.evaluate(()=>{
  shelterFound=false;shelterReady=false;salvage=0;bot.active=false;bot.salvaged=false;
  px=bot.x;pz=bot.z;py=floor=0;nearby=null;use();
  const prior={salvage,found:shelterFound,botSalvaged:bot.salvaged};
  px=shelter.x;pz=shelter.z;py=floor=0;use();
  const restored={salvage,found:shelterFound,ready:shelterReady};
  use();const repeat=salvage;recover();
  return {prior,restored,repeat,recovered:{salvage,found:shelterFound,ready:shelterReady}};
 });
 expect(r.prior).toEqual({salvage:1,found:false,botSalvaged:true});
 expect(r.restored).toEqual({salvage:0,found:true,ready:true});
 expect(r.repeat).toBe(0);expect(r.recovered).toEqual(r.restored);
});
