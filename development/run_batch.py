import json,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parent.parent
queue=root/"development/assignment_queue.json"
game=root/"index.html"
tests=root/"testing/mobile.spec.cjs"
tasks=json.loads(queue.read_text())
status=json.loads((root/"development/status.json").read_text())
if status.get("milestone",{}).get("ready"): raise SystemExit("Milestone acceptance gate: paused")
original=tests.read_text()
if not any(t["state"]=="pending" for t in tasks): raise SystemExit("No pending assignments")
checks={
"shelter-map":"""test('map reveals shelter only after discovery',async({page})=>{const r=await page.evaluate(()=>{shelterFound=false;openPanel('map');const before=document.getElementById('paneltext').textContent;shelterFound=true;shelterReady=false;openPanel('map');const after=document.getElementById('paneltext').textContent;return [before,after]});expect(r[0]).not.toContain('Shelter:');expect(r[1]).toContain('Shelter: needs repair')});""",
"cache-checkpoint":"""test('cache checkpoint preserves reward',async({page})=>{const r=await page.evaluate(()=>{px=0;pz=-10;py=floor=2.2;cacheFound=false;reserve=10;use();reserve=0;cacheFound=false;recover();return [reserve,cacheFound]});expect(r).toEqual([16,true])});""",
"cache-discovery":"""test('cache reward requires elevation',async({page})=>{const r=await page.evaluate(()=>{px=0;pz=-10;py=floor=0;cacheFound=false;reserve=10;use();return [reserve,cacheFound]});expect(r).toEqual([10,false])});""",
"cache-reward":"""test('cache reward once',async({page})=>{const r=await page.evaluate(()=>{px=0;pz=-10;py=floor=2.2;cacheFound=false;reserve=10;use();const first=reserve;use();return [first,reserve,cacheFound]});expect(r).toEqual([16,16,true])});""",
"cache-feedback":"""test('cache reward feedback',async({page})=>{const r=await page.evaluate(()=>{px=0;pz=-10;py=floor=2.2;cacheFound=false;use();return document.getElementById('msg').textContent});expect(r).toContain('6 rounds')});"""
}
def run(*args): subprocess.run(args,cwd=root,check=True)
for task in tasks:
    if task["state"]=="passed": continue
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
