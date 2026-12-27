import json,pathlib,subprocess,sys
from execution_guard import SUPPORTED, status_blocked, validate_queue
root=pathlib.Path(__file__).resolve().parent.parent
queue=root/"development/assignment_queue.json"
game=root/"index.html"
tests=root/"testing/mobile.spec.cjs"
tasks=json.loads(queue.read_text())
status=json.loads((root/"development/status.json").read_text())
if status.get("milestone",{}).get("ready"): raise SystemExit("Milestone acceptance gate: paused")
roadmap=json.loads((root/"development/approved_roadmap.json").read_text())
errors=validate_queue(tasks,roadmap)
if status_blocked(status) or errors: raise SystemExit("Admission blocked: "+"; ".join(errors or ["failed or blocked status"]))
original=tests.read_text()
if not any(t["state"]=="pending" for t in tasks): raise SystemExit("No pending assignments")
checks={
"shelter-no-component":"""test('shelter requires component',async({page})=>{const r=await page.evaluate(()=>{px=shelter.x;pz=shelter.z;py=floor=0;shelterReady=false;salvage=0;hp=30;use();return [salvage,hp,shelterReady,shelterFound]});expect(r).toEqual([0,30,false,true])});""",
"shelter-recovery":"""test('shelter restoration persists',async({page})=>{const r=await page.evaluate(()=>{px=shelter.x;pz=shelter.z;py=floor=0;shelterReady=false;salvage=2;use();shelterReady=false;shelterFound=false;salvage=9;recover();return [salvage,shelterReady,shelterFound]});expect(r).toEqual([1,true,true])});""",
"shelter-reuse":"""test('restored shelter heals without consuming component',async({page})=>{const r=await page.evaluate(()=>{px=shelter.x;pz=shelter.z;py=floor=0;shelterReady=true;salvage=2;hp=30;use();return [salvage,hp]});expect(r).toEqual([2,100])});""",
"salvage-active-guard":"""test('active machine cannot be salvaged',async({page})=>{const r=await page.evaluate(()=>{px=bot.x;pz=bot.z;py=floor=0;bot.active=true;bot.salvaged=false;reserve=10;salvage=0;use();return [reserve,salvage,bot.salvaged]});expect(r).toEqual([10,0,false])});""",
"salvage-once":"""test('machine salvage reward cannot repeat',async({page})=>{const r=await page.evaluate(()=>{px=bot.x;pz=bot.z;py=floor=0;bot.active=false;bot.salvaged=false;reserve=10;salvage=0;use();use();return [reserve,salvage]});expect(r).toEqual([16,1])});""",
"shelter-repair-cost":"""test('shelter repair consumes one component only',async({page})=>{const r=await page.evaluate(()=>{px=shelter.x;pz=shelter.z;py=floor=0;shelterReady=false;salvage=2;hp=30;use();use();return [salvage,hp,shelterReady]});expect(r).toEqual([1,100,true])});""",
"salvage-checkpoint":"""test('machine salvage persists after recovery',async({page})=>{const r=await page.evaluate(()=>{px=bot.x;pz=bot.z;py=floor=0;bot.active=false;bot.salvaged=false;reserve=10;salvage=0;use();reserve=0;salvage=0;bot.salvaged=false;recover();return [reserve,salvage,bot.salvaged]});expect(r).toEqual([16,1,true])});""",
"shelter-restored":"""test('restored shelter map status',async({page})=>{const r=await page.evaluate(()=>{shelterFound=true;shelterReady=true;openPanel('map');return document.getElementById('paneltext').textContent});expect(r).toContain('Shelter: restored')});""",
"shelter-marker":"""test('shelter marker respects discovery',async({page})=>{const r=await page.evaluate(()=>{const c=document.getElementById('mapcanvas').getContext('2d');shelterFound=false;openPanel('map');const a=Array.from(c.getImageData(293,135,1,1).data);shelterFound=true;openPanel('map');const b=Array.from(c.getImageData(293,135,1,1).data);return [a,b]});expect(r[0]).not.toEqual(r[1])});""",
"shelter-map":"""test('map reveals shelter only after discovery',async({page})=>{const r=await page.evaluate(()=>{shelterFound=false;openPanel('map');const before=document.getElementById('paneltext').textContent;shelterFound=true;shelterReady=false;openPanel('map');const after=document.getElementById('paneltext').textContent;return [before,after]});expect(r[0]).not.toContain('Shelter:');expect(r[1]).toContain('Shelter: needs repair')});""",
"cache-checkpoint":"""test('cache checkpoint preserves reward',async({page})=>{const r=await page.evaluate(()=>{px=0;pz=-10;py=floor=2.2;cacheFound=false;reserve=10;use();reserve=0;cacheFound=false;recover();return [reserve,cacheFound]});expect(r).toEqual([16,true])});""",
"cache-discovery":"""test('cache reward requires elevation',async({page})=>{const r=await page.evaluate(()=>{px=0;pz=-10;py=floor=0;cacheFound=false;reserve=10;use();return [reserve,cacheFound]});expect(r).toEqual([10,false])});""",
"cache-reward":"""test('cache reward once',async({page})=>{const r=await page.evaluate(()=>{px=0;pz=-10;py=floor=2.2;cacheFound=false;reserve=10;use();const first=reserve;use();return [first,reserve,cacheFound]});expect(r).toEqual([16,16,true])});""",
"cache-feedback":"""test('cache reward feedback',async({page})=>{const r=await page.evaluate(()=>{px=0;pz=-10;py=floor=2.2;cacheFound=false;use();return document.getElementById('msg').textContent});expect(r).toContain('6 rounds')});"""
}
assert set(checks)==SUPPORTED, "Handler registry mismatch"
def run(*args): subprocess.run(args,cwd=root,check=True)
# A direct invocation must not leave partially applied batch state if a later gate fails.
batch_game=game.read_bytes()
batch_queue=queue.read_bytes()
batch_tests=tests.read_bytes()
try:
    for task in tasks:
        if task["state"]!="pending": continue
        before=game.read_text()
        try:
            if task["id"]=="cache-reward": run(sys.executable,"development/gameplay_probe.py")
            elif task["id"]=="cache-feedback":
                # Deterministic follow-up to the AI-generated reward; no unrestricted code.
                old="Hidden supply cache recovered"
                assert before.count(old)==1
                game.write_text(before.replace(old,"Hidden supply cache recovered — 6 rounds added"))
            elif task["id"]=="cache-checkpoint":
                old="cacheFound=true;$(\'msg\').textContent=\'Hidden supply cache recovered — 6 rounds added\';"
                assert before.count(old)==1
                game.write_text(before.replace(old,old+"saveCheckpoint();"))
            elif task["id"]=="cache-discovery": pass # independent regression coverage
            elif task["id"]=="shelter-map":
                old="'Only explored ground is marked. You are the blue dot.'"
                assert before.count(old)==1
                game.write_text(before.replace(old,old+"+(shelterFound?' | Shelter: '+(shelterReady?'restored':'needs repair'):'')"))
            elif task["id"]=="shelter-restored": pass
            elif task["id"]=="shelter-marker":
                old="m.fillStyle='#235d92';m.beginPath();"
                assert before.count(old)==1
                game.write_text(before.replace(old,"if(shelterFound){m.fillStyle=shelterReady?'#356b48':'#a66b27';m.fillRect(300+shelter.x/5*12-3,210+shelter.z/5*8-3,7,7)}"+old))
            elif task["id"] in ("salvage-once","shelter-repair-cost","shelter-no-component","shelter-recovery","shelter-reuse","salvage-active-guard"): pass
            elif task["id"]=="salvage-checkpoint":
                old="bot.salvaged=true;reserve+=6;salvage++;"
                assert before.count(old)==1
                game.write_text(before.replace(old,old+"saveCheckpoint();"))
            else: raise ValueError("Unknown assignment")
            active=[t["id"] for t in tasks if t["state"]=="passed"]+[task["id"]]
            tests.write_text(original+"\n"+"\n".join(checks[k] for k in active if checks[k] not in original)+"\n")
            try:
                run("npx","playwright","test","--config=testing/playwright.config.cjs")
            except subprocess.CalledProcessError:
                print("Browser gate failed; retrying once without weakening tests",flush=True)
                run("npx","playwright","test","--config=testing/playwright.config.cjs")
            task["state"]="passed"
            queue.write_text(json.dumps(tasks,indent=2))
            print("Validated assignment:",task["id"],flush=True)
        except Exception:
            game.write_text(before)
            raise
        finally:
            tests.write_text(original)
    tests.write_text(original+"\n"+"\n".join(checks[t["id"]] for t in tasks if t["state"]=="passed" and checks[t["id"]] not in original)+"\n")
except BaseException:
    game.write_bytes(batch_game)
    queue.write_bytes(batch_queue)
    tests.write_bytes(batch_tests)
    raise
