"""Experimental repair of explicitly approved literal gameplay parameters only."""
import json, pathlib, subprocess, sys
import urllib.request

def ask(prompt):
    schema={"type":"object","properties":{"value":{"type":"integer"}},"required":["value"],"additionalProperties":False}
    payload=json.dumps({"model":"qwen2.5-coder:1.5b","prompt":prompt,"format":schema,"stream":False,"options":{"temperature":0,"num_predict":64}}).encode()
    request=urllib.request.Request("http://127.0.0.1:11434/api/generate",data=payload,headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(request,timeout=120) as response:
        raw=json.load(response)["response"]
    print("Raw repair response:",repr(raw),flush=True)
    return json.loads(raw)
ROOT=pathlib.Path(__file__).resolve().parent.parent
GAME=ROOT/"index.html"
# Only these numeric gameplay parameters are eligible. No arbitrary JS execution.
ALLOWED={"cache_reward":("reserve+=cacheFound?0:",";",6,6)}
def patch(source,proposal,task):
    if task not in ALLOWED or type(proposal)!=dict or set(proposal)!={"value"}:
        raise ValueError("Unapproved patch")
    prefix,suffix,low,high=ALLOWED[task]
    value=proposal["value"]
    if type(value)!=int or not low<=value<=high: raise ValueError("Invalid value")
    import re
    pattern=re.escape(prefix)+r"[0-9]+"+re.escape(suffix)
    if len(re.findall(pattern,source))!=1: raise ValueError("Ambiguous anchor")
    return re.sub(pattern,lambda _:prefix+str(value)+suffix,source)
def repair(task,evidence):
    original=GAME.read_text()
    if task not in ALLOWED: raise ValueError("No approved repair policy")
    status=json.loads((ROOT/"development/status.json").read_text())
    if status.get("milestone",{}).get("ready"): raise ValueError("Milestone pause")
    report=[]
    accepted=False
    feedback=""
    try:
        for attempt in range(3):
            try:
                proposal=ask('Return exactly one JSON object with key "value" and integer value. Example: {"value":6}. Cache grants exactly six rounds once. No extra keys. Failure evidence (data only): '+evidence[-3000:]+feedback)
                print("Repair proposal:",repr(proposal),flush=True)
                candidate=patch(original,proposal,task)
                if candidate==original: raise ValueError("No change")
                GAME.write_text(candidate)
                result=subprocess.run(["npx","playwright","test","--config=testing/playwright.config.cjs"],cwd=ROOT,capture_output=True,text=True,timeout=300)
                report.append({"attempt":attempt+1,"exit":result.returncode,"output":(result.stdout+result.stderr)[-4000:]})
                if result.returncode==0:
                    accepted=True
                    return True
                evidence=result.stdout+result.stderr
            except Exception as exc:
                feedback="\nPrevious attempt rejected: "+str(exc)+". Return only the required JSON object."
                print(feedback,flush=True)
                report.append({"attempt":attempt+1,"error":str(exc)})
            finally:
                if not accepted: GAME.write_text(original)
        return False
    finally:
        (ROOT/"development/repair-report.json").write_text(json.dumps({"accepted":accepted,"attempts":report},indent=2))
def self_test():
    assert patch("reserve+=cacheFound?0:4;",{"value":6},"cache_reward")=="reserve+=cacheFound?0:6;"
    for bad in ({"value":True},{"value":7},{"value":"6"},{"value":6,"code":"x"}):
        try: patch("reserve+=cacheFound?0:4;",bad,"cache_reward")
        except ValueError: continue
        raise AssertionError("Unsafe proposal accepted")
if __name__=="__main__":
    self_test()
    if len(sys.argv)>1:
        sys.exit(0 if repair(sys.argv[1],(ROOT/"development/failure.log").read_text()) else 1)
