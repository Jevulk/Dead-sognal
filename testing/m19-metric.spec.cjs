const {test,expect}=require('@playwright/test');
// Targeted R14 browser test; no new browser install or separate CI job.
test('M19 measured dam renders, accepts radio input and moves without drift',async({page},info)=>{
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('/development/m19-vertical-slice/index.html');
 await expect(page.locator('#objective')).toHaveText('Answer Walter’s radio call');
 await expect(page.locator('#map')).toBeVisible();
 const action=page.locator('#action');
 for(let i=0;i<20;i++){
   if(await page.evaluate(()=>window.m19test.state().stage)==='travel')break;
   await action.tap();
 }
 await expect(page.locator('#objective')).toHaveText('Meet Walter at Hawthorne Dam');
 const before=await page.evaluate(()=>window.m19test.state().pos);
 const right=page.locator('[data-key=right]');
 await right.scrollIntoViewIfNeeded();
 const box=await right.boundingBox();expect(box).not.toBeNull();
 await page.mouse.move(box.x+box.width/2,box.y+box.height/2);await page.mouse.down();
 await expect.poll(()=>page.evaluate(()=>window.m19test.state().pos.x)).toBeGreaterThan(before.x+.15);
 await page.mouse.up();const after=await page.evaluate(()=>window.m19test.state().pos);
 await page.waitForTimeout(250);
 expect(await page.evaluate(()=>window.m19test.state().pos)).toEqual(after);
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1)).toBe(true);
 expect(await page.evaluate(()=>{const c=document.getElementById('map');return c.getContext('2d').getImageData(c.width/2,c.height/2,1,1).data[3]})).toBe(255);
 expect(errors).toEqual([]);
 await page.screenshot({path:info.outputPath('m19-metric-graybox.png')});
});
