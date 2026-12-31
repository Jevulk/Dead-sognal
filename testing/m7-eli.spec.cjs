const {test,expect}=require('@playwright/test');
test('M7 E06 shelter rehearsal: real controls, collision, durable checkpoint and M19 handoff',async({page})=>{
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('/development/eli-arc/index.html');
 await page.evaluate(()=>{localStorage.removeItem('dead-signal-m7-e06-linked-v1:review');sessionStorage.removeItem(createEliHistory().storageKey)});
 await page.reload();const state=()=>page.evaluate(()=>game.state());
 await expect(page.locator('#objective')).toHaveText('Approach the shelter entrance to meet Eli and his mother');
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBe(true);
 // The on-screen button must move Jack and stop on release.
 const right=page.locator('[data-key=right]');await right.scrollIntoViewIfNeeded();let box=await right.boundingBox();expect(box).not.toBeNull();
 await page.mouse.move(box.x+box.width/2,box.y+box.height/2);await page.mouse.down();await expect.poll(async()=> (await state()).jack.x).toBeGreaterThan(2.25);await page.mouse.up();
 let pos=(await state()).jack;await page.waitForTimeout(160);expect((await state()).jack).toEqual(pos);
 const step=(dx,dy,n)=>page.evaluate(([x,y,num])=>{for(let i=0;i<num;i++)game.tick(x,y,.05);render()},[dx,dy,n]);
 await step(1,0,8);await expect(page.locator('#action')).toBeDisabled();expect((await state()).phase).toBe('approach');await step(1,0,60);expect((await state()).approached).toBe(true);expect(await page.evaluate(()=>game.inApproach(game.state().jack))).toBe(true);
 await expect(page.locator('#line')).toContainText("We don't know where we're supposed to go.");
 await page.locator('#action').click();await page.reload();await expect(page.locator('#line')).toContainText("Let's get you somewhere safe.");
 await page.locator('#action').click();await expect(page.locator('#objective')).toHaveText('Help Eli and his mother reach safety');
 await step(0,-1,35);await step(1,0,85);expect((await state()).jack.x).toBeLessThan(9);expect((await state()).history.safe).toBe(false);await step(0,1,35);
 await page.evaluate(()=>{for(let i=0;i<200&&game.state().phase==='escort';i++){let p=game.state().jack;game.tick(p.x<13?1:0,p.y<5.9?1:p.y>6.1?-1:0,.05)}render()});
 expect((await state()).phase).toBe('farewell');expect(await page.evaluate(()=>['jack','mother','eli'].every(k=>game.safe(game.state()[k])))).toBe(true);
 for(let i=0;i<4;i++)await page.locator('#action').click();
 expect((await state()).phase).toBe('free');expect((await state()).history.completed).toBe(false);
 await expect(page.locator('#objective')).toHaveText('Return to the loading door when ready to rest');
 await step(0,1,20);await expect(page.locator('#objective')).toHaveText('Return to the loading door when ready to rest');await expect(page.locator('#direction')).not.toBeEmpty();const roaming=(await state()).jack;await page.locator('#saveNow').click();await expect(page.locator('#save')).toContainText('Linked world and objective checkpoint saved');await page.reload();expect((await state()).jack).toEqual(roaming);expect(await page.evaluate(()=>linked.inspect().objectives.active)).toBe('M07-O10');await step(0,-1,20);await page.locator('#saveNow').click();
 await page.reload();await expect(page.locator('#objective')).toHaveText('Return to the loading door when ready to rest');
 await page.locator('#journal summary').click();expect(await page.locator('#completedList li').count()).toBe(4);await page.locator('#journal summary').click();
 await page.evaluate(()=>{for(let i=0;i<50&&game.state().jack.x>10.15;i++)game.tick(-1,0,.05);render()});
 for(let i=0;i<3;i++)await page.locator('#action').click();
 await expect(page.locator('#dawn')).toBeVisible();await page.reload();await expect(page.locator('#dawn')).toBeVisible();expect((await state()).preRest).toBe(true);
 await page.locator('#dawn').click();await page.reload();await expect(page.locator('#line')).toContainText("South door’s clear".replace('’',"'"));expect((await state()).history.completed).toBe(false);
 await page.locator('#finish').click();expect((await state()).history.completed).toBe(true);await page.reload();
 await expect(page.locator('#objective')).toHaveText('Continue through the exposed south service door');await expect(page.locator('#handoff')).toBeVisible();await page.locator('#handoff').click();await expect(page).toHaveURL(/m19-continuity\/index.html/);
 expect(await page.evaluate(()=>window.m19test.state().eliHistory)).toBe('helped');
 expect(await page.evaluate(()=>window.m19test.sceneLines('supplies').some(x=>x.includes('my mom was scared')))).toBe(true);expect(errors).toEqual([]);
});

test('campaign objective graph and guidance contract',()=>{
 require('node:child_process').execFileSync(process.execPath,[require('node:path').resolve(__dirname,'../development/objectives/test.cjs')],{stdio:'pipe'});
});
