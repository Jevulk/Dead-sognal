const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{let browser=await chromium.launch({executablePath:process.env.CHROMIUM||chromium.executablePath(),args:['--no-sandbox']});try{
let page=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:2});let errors=[];page.on('pageerror',e=>errors.push(e.message));await page.goto(pathToFileURL(path.join(__dirname,'index.html')).href);
await page.locator('#action').tap();assert.equal(await page.evaluate(()=>window.m19test.state().dialogue.id),'radio');
await page.evaluate(()=>{const t=window.m19test,state=t.state,grid=.25,known=new Map();
function go(tx,ty){let p=state().pos,k=(x,y)=>x+','+y;let start=[Math.round(p.x/grid),Math.round(p.y/grid)],end=[Math.round(tx/grid),Math.round(ty/grid)],q=[start],parent=new Map([[k(...start),null]]);
function can(x,y){let h=k(x,y);if(!known.has(h))known.set(h,t.walkable(x*grid,y*grid));return known.get(h)}
for(let i=0;i<q.length&&!parent.has(k(...end));i++){let [x,y]=q[i];for(let [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){let nx=x+dx,ny=y+dy,h=k(nx,ny);if(!parent.has(h)&&can(nx,ny)){parent.set(h,[x,y]);q.push([nx,ny])}}}
if(!parent.has(k(...end)))throw Error('no route');let route=[],v=end;while(k(...v)!==k(...start)){route.push(v);v=parent.get(k(...v))}for(let [x,y] of route.reverse()){let p=state().pos;t.move(x*grid-p.x,y*grid-p.y)}}
function finish(){for(let n=0;state().dialogue&&n<40;n++)t.action();if(state().dialogue)throw Error('dialogue incomplete')}
finish();go(...t.positions.walter);t.action();t.action();for(let i=0;i<6;i++)t.warnStep();for(let e of t.roster){go(e.x,e.y);t.action()}
go(...t.positions.shelter);t.action();finish();go(...t.positions.walter);t.action();finish();for(let p of t.tokenProps){if(p.bank==='near'){go(...p.xy);t.action()}}
go(...t.positions.plaque);t.action();finish();go(...t.positions.relay);if(state().stage!=='puzzle')throw Error(state().stage);t.selectToken(state().terminal.found[0]);});
const state=()=>page.evaluate(()=>window.m19test.state());const busy=()=>page.evaluate(()=>window.m19test.powerBusy());const settle=()=>page.waitForFunction(()=>!window.m19test.powerBusy());
const id=(await state()).selected;let slot=page.locator('#terminalSlots button').first();await slot.tap();assert.equal((await state()).terminal.cells[0],null);assert.equal(await busy(),true);assert.equal(await page.locator('#terminalPower').isDisabled(),true);await settle();assert.equal((await state()).terminal.cells[0],id);
await page.locator('#rotateToken').tap();assert.equal((await state()).terminal.turns[id],0);await settle();assert.equal((await state()).terminal.turns[id],1);
await page.locator('#removeToken').tap();await settle();assert.equal((await state()).terminal.cells[0],null);
await page.locator('#terminalPower').tap();assert.equal((await state()).terminal.result,'off');await settle();assert.equal((await state()).terminal.result,'red');assert.equal(await page.locator('#red').evaluate(x=>x.classList.contains('on')),true);
await page.locator('#terminalPower').tap();await settle();assert.equal((await state()).terminal.result,'off');
for(let [width,height] of [[390,844],[844,390]]){await page.setViewportSize({width,height});assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);assert.equal(await page.locator('#terminalPower').isVisible(),true)}
assert.deepEqual(errors,[]);console.log('PASS Chromium mobile-sized touch controls: radio, real DOM placement and rotate/remove, delayed mutation, lock, red lamp, power off, portrait/landscape widths; no physical iPhone or WebKit');
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exit(1)});
