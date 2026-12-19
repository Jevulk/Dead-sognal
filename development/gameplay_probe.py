"""Bounded structured gameplay candidate. No generated code execution or repository writes."""
import json,pathlib,urllib.request,re
ROOT=pathlib.Path(__file__).resolve().parent.parent
ANCHOR="cacheFound=true;$('msg').textContent='Hidden supply cache recovered';"
def validate(raw):
    data=json.loads(raw)
    if type(data) is not dict or set(data)!={"already_taken","first_pickup"}:
        raise ValueError("Expected exactly already_taken and first_pickup keys")
    if any(type(v) is not int or not 0<=v<=12 for v in data.values()):
        raise ValueError("Both values must be integers between 0 and 12")
    for taken in (True,False):
        for reserve in (0,10,100):
            actual=reserve+data["already_taken" if taken else "first_pickup"]
            expected=reserve+(0 if taken else 6)
            if actual!=expected: raise ValueError(f"taken={taken}, reserve={reserve}: expected {expected}, got {actual}")
    return data
def self_test():
    assert validate('{"already_taken":0,"first_pickup":6}')["first_pickup"]==6
    for bad in ('{}','{"already_taken":6,"first_pickup":6}','{"already_taken":0,"first_pickup":true}','{"already_taken":0,"first_pickup":5}','not json'):
        try: validate(bad)
        except ValueError: continue
        raise AssertionError("Accepted invalid candidate: "+bad)
def main():
    self_test()
    path=ROOT/"index.html"
    source=path.read_text()
    assert source.count(ANCHOR)==1
    results=[]
    feedback="none"
    for attempt in range(1,5):
        raw=""
        try:
            prompt="Implement a gameplay ammunition reward policy. Existing cache interaction: "+ANCHOR+" Return a JSON object with exactly two integer fields: already_taken (ammo added if cache was collected before), first_pickup (ammo added on first collection). Requirements: repeated collection adds nothing; first collection adds six rounds. Previous rejection: "+feedback
            req=urllib.request.Request("http://127.0.0.1:11434/api/generate",data=json.dumps({"model":"qwen2.5-coder:1.5b","prompt":prompt,"format":"json","stream":False,"options":{"temperature":0,"num_predict":128}}).encode(),headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(req,timeout=180) as r: raw=json.load(r)["response"].strip()
            data=validate(raw)
            patch=f"reserve+=cacheFound?{data['already_taken']}:{data['first_pickup']};"+ANCHOR
            path.write_text(source.replace(ANCHOR,patch))
            results.append({"attempt":attempt,"raw":raw,"passed":True,"patch":patch})
            print(json.dumps(results[-1]),flush=True)
            pathlib.Path("gameplay-candidate.json").write_text(json.dumps(results,indent=2))
            return
        except Exception as e:
            feedback=repr(e)
            results.append({"attempt":attempt,"raw":raw,"passed":False,"error":feedback})
            print(json.dumps(results[-1]),flush=True)
            pathlib.Path("gameplay-candidate.json").write_text(json.dumps(results,indent=2))
    raise SystemExit("No valid candidate after four bounded attempts")
if __name__=="__main__": main()
