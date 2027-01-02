const {test,expect}=require('@playwright/test');
const data=require('../development/m19-terminal/terminal.json'),engine=require('../development/m19-terminal/engine.js')(data);
const solution=engine.solve(); // test-only independent solver; never in the player-facing interface.
test('M19 R22r latest prototype: real controls, native browser canvas, complete mission state and map parity',async({page})=>{
 test.setTimeout(90000);
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('/development/m19-continuity/index.html');
 await expect(page.locator('#objective')).toHaveText('Answer Walter’s radio call');
 await page.locator('#difficulty').selectOption('difficult');
 expect(await page.evaluate(()=>window.m19test.state().hintMode)).toBe('difficult');
 await expect(page.locator('#map')).toBeVisible();
 await expect(page.locator('#objectiveArtwork')).toHaveCSS('opacity','0');
 await expect.poll(()=>page.locator('#objectiveArtwork').evaluate(e=>e.complete&&e.naturalWidth>0)).toBe(true);
 // Real input smoke before deterministic accelerated mission traversal.
 const action=page.locator('#action');
 for(let i=0;i<20;i++){if(await page.evaluate(()=>window.m19test.state().stage)==='travel')break;await action.tap()}
 await expect(page.locator('#objective')).toHaveText('Meet Walter at Hawthorne Dam');
 await expect(page.locator('#guidanceDetail')).toContainText('explore before committing');
 const before=await page.evaluate(()=>window.m19test.state().pos);
 const right=page.locator('[data-key=right]');await right.scrollIntoViewIfNeeded();let box=await right.boundingBox();expect(box).not.toBeNull();
 await page.mouse.move(box.x+box.width/2,box.y+box.height/2);await page.mouse.down();
 await expect.poll(()=>page.evaluate(()=>window.m19test.state().pos.x)).toBeGreaterThan(before.x+.15);
 await page.mouse.up();const released=await page.evaluate(()=>window.m19test.state().pos);
 await page.waitForTimeout(250);expect(await page.evaluate(()=>window.m19test.state().pos)).toEqual(released);await page.locator('#savePosition').tap();await expect(page.locator('#damSaveStatus')).toContainText('Last linked checkpoint saved');await page.reload();expect(await page.evaluate(()=>window.m19test.state().pos)).toEqual(released);expect(await page.evaluate(()=>window.m19test.linkedState().objectives.active)).toBe('M19-O02');
 await expect(page.locator('#objective')).toHaveText('Meet Walter at Hawthorne Dam');await expect(page.locator('#guidanceDirection')).toContainText('Walter');
 // Test hooks step along actual collision-checked coordinates, not teleportation or a human playtime claim.
 const first=await page.evaluate(()=>{
  const t=window.m19test,assert=(v,m)=>{if(!v)throw Error(m)},grid=.25,known=new Map();
  const go=(tx,ty)=>{const p=t.state().pos,k=(x,y)=>x+','+y,start=[Math.round(p.x/grid),Math.round(p.y/grid)],end=[Math.round(tx/grid),Math.round(ty/grid)],q=[start],parent=new Map([[k(...start),null]]);
   function can(x,y){let h=k(x,y);if(!known.has(h))known.set(h,t.walkable(x*grid,y*grid));return known.get(h)}
   for(let i=0;i<q.length&&!parent.has(k(...end));i++){let [x,y]=q[i];for(let [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){let nx=x+dx,ny=y+dy,h=k(nx,ny);if(!parent.has(h)&&can(nx,ny)){parent.set(h,[x,y]);q.push([nx,ny])}}}
   assert(parent.has(k(...end)),'route unavailable');let route=[],v=end;while(k(...v)!==k(...start)){route.push(v);v=parent.get(k(...v))}
   for(let [x,y] of route.reverse()){let p=t.state().pos;t.move(x*grid-p.x,y*grid-p.y)}
   const actual=t.state().pos;assert(Math.abs(actual.x-end[0]*grid)<1e-5&&Math.abs(actual.y-end[1]*grid)<1e-5,'route did not reach destination')};
  const finish=()=>{for(let i=0;i<40&&t.state().dialogue;i++)t.action();assert(!t.state().dialogue,'dialogue incomplete')};
  window.__m19Acceptance={go,finish,assert};
  go(...t.positions.walter);t.action();finish();assert(t.state().committed&&t.state().stage==='talk','commit gate');
  t.action();t.action();assert(t.state().dialogue.id==='inspection','inspection active');t.encounterTick(4.5);assert(t.state().stage==='talk','inspection ongoing');t.encounterTick(.5);assert(t.state().stage==='warning'&&!t.state().dialogue&&t.state().deferredInspection.fromIndex===1,'warning interrupts active inspection');assert(t.encounterState().ground.length===3&&t.encounterState().observer!==null,'roster');
  t.death('Eli');assert(t.state().failed,'protected death');t.restore();assert(t.state().watcher&&t.state().stage==='warning','pre-event restore');
  for(let i=0;i<6;i++)t.warnStep();assert(t.state().watcherDestroyedBy==='Sentinel 1','destruction attribution');t.encounterTick(60);
  assert(t.encounterState().observer===null&&t.state().enemy.filter(Boolean).length===3,'observer independent');
  for(let e of t.roster){go(e.x,e.y);t.action()}assert(t.state().stage==='combat'&&!t.protectionStatus().ready,'early clearance must not complete protection');
  go(...t.positions.shelter);t.action();assert(!t.state().dialogue,'no early postbattle dialogue');for(let i=0;i<1000&&t.state().stage==='combat';i++)t.presenceTick(.05);assert(t.state().stage==='after'&&t.protectionStatus().ready,'physical shelter arrival gate');
  return {view:t.view3DState(),ring:t.ringState()};
 });
 expect(first.view.available).toBe(true);expect(first.ring).toBe('hidden');
 await expect(page.locator('#objective')).toHaveText('Protect Walter and Eli');
 await page.locator('#view3D').tap();await expect(page.locator('#postbattleCanvas')).toBeVisible();
 expect(await page.evaluate(()=>document.getElementById('postbattleCanvas').getContext('2d').getImageData(450,230,1,1).data[3])).toBeGreaterThan(0);
 const beforeOrbit=await page.evaluate(()=>window.m19test.state());await page.locator('#orbitLeft').tap();expect(await page.evaluate(()=>window.m19test.state())).toEqual(beforeOrbit);
 await page.evaluate(()=>{const t=window.m19test,{go,finish,assert}=window.__m19Acceptance;t.action();finish();assert(t.state().stage==='tag'&&t.state().inspectionResumed,'postbattle and deferred inspection dialogue');go(...t.positions.walter);t.action();assert(!t.state().dialogue&&!t.workshopStatus().ready,'no workshop teleport');for(let i=0;i<1500&&!t.workshopStatus().ready;i++)t.presenceTick(.05);assert(t.workshopStatus().ready,'workshop arrival');t.action();t.action();assert(t.state().dialogue.index===1&&t.clueProgress()===0,'clue pose starts');t.action();assert(t.state().dialogue.index===1&&!t.state().cluePresented,'no skipped clue gesture');for(let i=0;i<10;i++)t.presenceTick(.05);assert(t.clueProgress()===1,'clue gesture presented');t.action();finish();assert(t.state().cluePresented&&t.ringState()==='search'&&t.mapPresentation().local==='search','repair gate')});
 await expect(page.locator('#ring')).toBeVisible();
 await expect(page.locator('#objective')).toHaveText('Repair Dam Communications');expect(await page.evaluate(()=>window.m19test.objectiveView().target)).toBeNull();
 let placement=await page.locator('#ring').evaluate(e=>[e.style.left,e.style.top,e.style.width,e.style.height]);
 await page.locator('#atlasView').tap();expect(await page.locator('#ring').evaluate(e=>[e.style.left,e.style.top,e.style.width,e.style.height])).toEqual(placement);
 await page.locator('#playerView').tap();expect(await page.locator('#objectiveArtwork').evaluate(e=>e.style.clipPath)).toContain('ellipse');
 expect(solution.length).toBe(1);
 const result=await page.evaluate(sol=>{
  const t=window.m19test,{go,finish,assert}=window.__m19Acceptance;
  const contact=(fn,...args)=>{assert(fn(...args),'contact rejected');const m=t.contactState();assert(m,'missing contact');if(m.kind==='rotate'&&m.binding.clip)assert([0,375,700,1042,1500].some(ms=>Math.abs(t.skeletalSample(ms).postureOffsetDegrees)>0),'refined baseline turn');if(m.kind==='rotate'&&!m.binding.clip)assert(t.skeletalSample(500)===null,'unsupported angle stays fallback');t.powerTick(m.start+2000);assert(!t.powerBusy(),'contact not released')};
  const pickup=p=>{go(...p.xy);const n=t.state().terminal.found.length;t.action();const m=t.contactState();assert(m?.kind==='pickup'&&m.payload.id===p.id,'pickup started');t.powerTick(m.start+280);assert(t.state().terminal.found.length===n,'no precontact inventory');t.powerTick(m.start+650);assert(t.state().terminal.found.length===n+1,'pickup committed');t.powerTick(m.start+950);assert(!t.powerBusy(),'pickup released')};for(let p of t.tokenProps.filter(p=>p.bank==='near'))pickup(p)
  const waitPresence=(status,name)=>{const resync=t.presenceState().resyncs;for(let i=0;i<1500&&!status().ready;i++)t.presenceTick(.05);assert(status().ready,name+' arrival');assert(t.presenceState().resyncs===resync,name+' no resync')};
  go(...t.positions.plaque);if(!t.plaqueStatus().ready){t.action();assert(!t.state().dialogue,'plaque waits for Worker B')}waitPresence(t.plaqueStatus,'plaque');t.action();finish();assert(t.state().farTag&&t.mapPresentation().local==='terminal','local discovery gate');assert(t.objectiveView().main.id==='M19-O05'&&JSON.stringify(t.objectiveView().target)===JSON.stringify(t.positions.relay),'exact local guide only after discovery');
  for(let p of t.tokenProps.filter(p=>p.bank==='far'))pickup(p)
  assert(t.state().terminal.found.length===9,'token collection');go(...t.positions.relay);
  assert(t.state().hintMode==='difficult'&&document.querySelector('#difficulty').disabled,'difficulty locked');
  assert(t.hint('normal')===null,'no mode bypass');
  const beforeHint=JSON.stringify(t.state().terminal.cells);document.querySelector('#boyHint').click();
  assert(t.state().terminal.hints===1&&t.state().hintNotes.length===1&&t.state().hintNotes[0]==='Start with the two bank marks Walter showed us.','one approved difficult note');
  assert(document.querySelector('#boyHint').disabled&&t.hint('difficult')===null,'hint budget exhausted');
  assert(JSON.stringify(t.state().terminal.cells)===beforeHint&&t.state().terminal.result==='off','hint does not solve');

  contact(t.powerTerminal);assert(t.state().terminal.result==='red'&&!t.state().failed,'incomplete power retry');contact(t.powerTerminal);
  for(let [i,[id,r]] of sol.entries()){
   assert(t.selectToken(id),'token select');assert(t.placeToken(i),'place request');
   const m=t.contactState();assert(m.binding.clip==='R19_S'+String(i+1).padStart(2,'0')+'_place','source reference');
   const reference=document.querySelector('#skeletalReference');assert(t.skeletalSample(0).frame===1,'actual skeletal start');if(!matchMedia('(prefers-reduced-motion: reduce)').matches)assert(reference.style.display==='block','skeletal reference visible');const proxy=document.querySelector('#terminalSlots .contact-projection');assert(proxy&&proxy.style.opacity==='0','pre-grip token hidden');
   t.powerTick(m.start+375);const grip=document.querySelector('#terminalSlots .contact-projection');assert(grip&&grip.style.opacity==='1','grip projection visible');
   assert(t.state().terminal.cells[i]===null,'no precommit seating');assert(t.skeletalSample(375).frame===10,'grip sample aligned');
   t.powerTick(m.start+1042);assert(t.state().terminal.cells[i]===id&&!document.querySelector('#terminalSlots .contact-projection'),'seat at detent');
   t.powerTick(m.start+1500);assert(t.skeletalSample(0)===null&&reference.style.display==='none','reference released');
   for(let j=0;j<r;j++)contact(t.rotateToken)
  }
  assert(t.state().terminal.result==='off','no unpowered validation');contact(t.powerTerminal);assert(t.state().terminal.result==='green'&&t.ringState()==='search'&&!t.state().link,'green not acknowledged');
  if(!t.relayStatus().ready){const idx=t.state().dialogue.index;t.action();assert(t.state().dialogue.index===idx&&!t.state().link,'ack waits for Worker B')}waitPresence(t.relayStatus,'relay');finish();assert(t.state().link&&t.ringState()==='hidden','both bank ack');assert(t.objectiveView().main.id==='M19-O06','closing objective only after both banks acknowledge');
  t.death('Jack');t.restore();assert(t.state().link&&t.state().terminal.found.length===9,'post-link recovery');
  go(...t.positions.forecourt);if(!t.forecourtStatus().ready){t.action();assert(!t.state().dialogue&&!t.state().supply,'forecourt waits for group')}waitPresence(t.forecourtStatus,'forecourt');t.action();finish();assert(t.state().supply,'supply coordination');assert(t.view3DState().available,'forecourt view available');const beforeView=JSON.stringify(t.state());document.querySelector('#view3D').click();assert(t.view3DState().active&&JSON.stringify(t.state())===beforeView,'forecourt view does not alter game state');
  assert(t.handoff()===null,'no handoff after supplies');const carrierPremature=t.state().carrier;assert(!carrierPremature,'no carrier before message');
  t.action();assert(t.handoff()===null,'no handoff during farewell');assert(t.presenceMix().water<.22&&t.presenceMix().machine<.07,'local forecourt ambience attenuated during dialogue');assert(t.state().carrier&&t.state().carrierJournal.source==='Refuge','carrier message gate');while(t.state().dialogue&&t.state().line!=='Eli: You coming back?')t.action();assert(t.state().line==='Eli: You coming back?','farewell beat');t.presenceTick(.05);assert(t.presenceState().jack.dialogueFocus==='Eli','Jack faces Eli');finish();assert(t.state().completed&&!t.state().committed,'farewell');assert(!t.view3DState().active,'forecourt view closes after completion');assert(t.presenceMix().water===0&&t.presenceMix().machine===0,'ambient mission-end fade target');
  const handoff=t.handoff();assert(handoff.world.hawthorneDamCommunications==='both-banks-acknowledged'&&handoff.next.objective==='Return to Refuge'&&handoff.next.destination===null&&handoff.next.actionableFamilyEvidence===false,'constrained completion handoff');t.restore();assert(JSON.stringify(t.handoff())===JSON.stringify(handoff),'handoff checkpoint');return {done:t.state().stage,carrierPremature,ring:t.ringState(),history:t.state().history};
 },solution[0]);
 expect(result.done).toBe('done');expect(result.ring).toBe('hidden');
 await expect(page.locator('#objective')).toHaveText('Return to Refuge');await expect(page.locator('#guidanceDetail')).toContainText('Mission 19 complete');await page.locator('#objectiveJournal summary').tap();await expect(page.locator('#objectiveHistory li')).toHaveCount(6);
 expect(result.history.some(x=>x.includes('Refuge found a match. One of the medical transports.'))).toBe(true);
 expect(result.carrierPremature).toBe(false);await page.reload();await expect(page.locator('#objective')).toHaveText('Return to Refuge');expect(await page.evaluate(()=>window.m19test.state().terminal.ack)).toBe(true);expect(await page.evaluate(()=>window.m19test.linkedState().objectives.active)).toBe('M20-O01');
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1)).toBe(true);
 await page.locator('#refugeContinuation a').tap();await expect(page).toHaveURL(/m20-entry\/index.html/);await expect(page.locator('#objective')).toHaveText('Return to Refuge');await expect(page.locator('#ready')).toBeVisible();const pin=await page.locator('#pin').evaluate(e=>[e.style.left,e.style.top]);await page.locator('#atlasMap').tap();expect(await page.locator('#pin').evaluate(e=>[e.style.left,e.style.top])).toEqual(pin);await page.reload();await expect(page.locator('#objective')).toHaveText('Return to Refuge');await expect(page.locator('#investigation')).toBeHidden();await page.locator('#travelForward').tap();const position=await page.locator('#travelJack').evaluate(e=>[e.style.left,e.style.top]);await page.reload();expect(await page.locator('#travelJack').evaluate(e=>[e.style.left,e.style.top])).toEqual(position);await page.evaluate(()=>{for(let i=0;i<31;i++)document.querySelector('#travelForward').click()});await expect(page.locator('#objective')).toHaveText('Corroborate the medical transport lead');await expect(page.locator('#investigation')).toBeVisible();await expect(page.locator('#recordGap')).toBeDisabled();await page.locator('#refugeReport').tap();await page.locator('#ethanNote').tap();await page.locator('#recordGap').tap();await page.reload();await expect(page.locator('#gapStatus')).toContainText('Missing verification recorded');await expect(page.locator('#identityPuzzle')).toBeVisible();await page.locator('#transferRecord').selectOption('T1');await page.locator('#inspectionRecord').selectOption('I1');await page.locator('#verifyIdentity').tap();await expect(page.locator('#matchStatus')).toContainText('inspection seal');await page.locator('#transferRecord').selectOption('T2');await page.locator('#inspectionRecord').selectOption('I3');await page.locator('#verifyIdentity').tap();await expect(page.locator('#objective')).toHaveText('Establish the transport recovery opportunity');await expect(page.locator('#matchStatus')).toContainText('Rehearsal match confirmed');await page.reload();await expect(page.locator('#verifyIdentity')).toBeDisabled();await expect(page.locator('#recoveryNext')).toBeVisible();await expect(page.locator('#localRecovery')).toBeVisible();await page.locator('#recoveryAction').tap();await expect(page.locator('#objective')).toHaveText('Reach the medical transport');await page.reload();await expect(page.locator('#objective')).toHaveText('Reach the medical transport');await page.evaluate(()=>{for(let i=0;i<14;i++)document.querySelector('#recoveryAction').click()});await expect(page.locator('#playbackReady')).toBeVisible();await expect(page.locator('#recoveryAction')).toBeDisabled();await expect(page.locator('#objective')).toHaveText('Playback ready · encounter staging pending');await page.locator('#fightStart').tap();await expect(page.locator('#travelBack')).toBeDisabled();await page.locator('#fightPersonnel').tap();await page.locator('#fightCover').tap();await page.locator('#fightPersonnel').tap();await page.locator('#fightCover').tap();await page.locator('#fightMachine').tap();await expect(page.locator('#recordingPanel')).toBeVisible();await expect(page.locator('#objective')).toHaveText('Review Claire’s recording');await page.locator('#recordingSkip').tap();await expect(page.locator('#objective')).toHaveText('Reflect on the recording');await page.locator('#reflectionNext').tap();await page.locator('#breakerClear').tap();await page.locator('#responderAid').tap();await expect(page.locator('#pinLabel')).toHaveText('Mercer residence');await page.reload();await expect(page.locator('#homeHandoff')).toBeVisible();await page.locator('#travelBack').tap();await expect(page.locator('#investigation')).toBeHidden();await page.locator('#travelForward').tap();await expect(page.locator('#gapStatus')).toContainText('Missing verification recorded');await page.evaluate(()=>{for(let i=0;i<24;i++)document.querySelector('#homeForward').click()});await expect(page.locator('#evidenceWall')).toBeVisible();await expect(page.locator('#wallReference')).toBeVisible();await page.locator('#freightA').tap();await expect(page.locator('#wallMotion')).toBeVisible();await expect(page.locator('#freightB')).toBeDisabled();await expect(page.locator('#jackDeduction')).toContainText('I don’t think that’s right');await expect(page.locator('#freightB')).toBeEnabled();await page.locator('#freightA').tap();await expect(page.locator('#jackDeduction')).toContainText('that mark is different');await page.locator('#freightB').tap();await page.locator('#surveyRegistration').selectOption('switch');await page.locator('#compareSurvey').tap();await expect(page.locator('#jackDeduction')).toContainText('doesn’t line up');await page.locator('#rotateRight').tap();await page.locator('#surveyRegistration').selectOption('bridge');await page.locator('#compareSurvey').tap();await page.locator('#branchA').tap();await expect(page.locator('#pinLabel')).toHaveText('Mercer residence');await page.locator('#branchB').tap();await expect(page.locator('#pinLabel')).toHaveText('Helix');const helixPin=await page.locator('#pin').evaluate(e=>[e.style.left,e.style.top]);await page.locator('#playerMap').tap();await expect(page.locator('#pinLabel')).toHaveText('Helix');expect(await page.locator('#pin').evaluate(e=>[e.style.left,e.style.top])).toEqual(helixPin);await page.locator('#atlasMap').tap();await expect(page.locator('#pinLabel')).toHaveText('Helix');expect(await page.locator('#pin').evaluate(e=>[e.style.left,e.style.top])).toEqual(helixPin);await expect(page.locator('#jackEmotion')).toHaveText('Relief and resolve');await page.reload();await expect(page.locator('#wallHandoff')).toBeVisible();await expect(page.locator('#homeBack')).toBeDisabled();await expect(page.locator('#pinLabel')).toHaveText('Helix');expect(await page.locator('#pin').evaluate(e=>[e.style.left,e.style.top])).toEqual(helixPin);expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1)).toBe(true);expect(errors).toEqual([]);
});

test('M19 R22s reads earned history from isolated checkpoint across reloads',async({page})=>{
 await page.goto('/development/m19-continuity/index.html');
 const read=()=>page.evaluate(()=>({history:window.m19test.state().eliHistory,thanks:window.m19test.sceneLines('supplies').some(x=>x.includes('my mom was scared'))}));
 expect(await read()).toEqual({history:'unknown',thanks:false});
 await page.evaluate(()=>{const h=createEliHistory();let s=h.initial();for(const event of ['meet','reachSafety','farewell'])s=h.transition(s,event);if(!h.write(sessionStorage,s))throw Error('checkpoint unavailable')});
 await page.reload();expect(await read()).toEqual({history:'met',thanks:false});
 await page.evaluate(()=>{const h=createEliHistory();const s=h.transition(h.resume(sessionStorage),'completeM7');if(!h.write(sessionStorage,s))throw Error('checkpoint unavailable')});
 await page.reload();expect(await read()).toEqual({history:'helped',thanks:true});
 await page.locator('#restart').tap();expect(await read()).toEqual({history:'helped',thanks:true});
 await page.evaluate(()=>{const h=createEliHistory();sessionStorage.setItem(h.storageKey,'{corrupt')});
 await page.reload();expect(await read()).toEqual({history:'unknown',thanks:false});
});
