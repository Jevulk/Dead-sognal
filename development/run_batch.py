import json,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parent.parent
queue=root/"development/assignment_queue.json"
game=root/"index.html"
tests=root/"testing/mobile.spec.cjs"
tasks=json.loads(queue.read_text())
status=json.loads((root/"development/status.json").read_text())
if status.get("milestone",{}).get("ready"): raise SystemExit("Milestone acceptance gate: paused")
original=tests.read_text()
checks={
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
        else: raise ValueError("Unknown assignment")
        active=[t["id"] for t in tasks if t["state"]=="passed"]+[task["id"]]
        tests.write_text(original+"\n"+"\n".join(checks[k] for k in active)+"\n")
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
tests.write_text(original+"\n"+"\n".join(checks[t["id"]] for t in tasks if t["state"]=="passed")+"\n")
