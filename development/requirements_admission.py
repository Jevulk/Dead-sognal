"""Conservative requirements-to-test admission report; no automatic code generation."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def evaluate(rows,roadmap,queue):
    supported={x["id"] for x in roadmap}
    passed={x["id"] for x in queue if x["state"]=="passed"}
    queued={x["id"] for x in queue}
    result=[]
    for r in rows:
        a=r.get("assignment",{})
        t=r.get("test",{})
        blockers=[]
        if r.get("status")!="ready": blockers.append("requirement not engineering-ready")
        if a.get("state")!="ready": blockers.append("assignment not approved")
        if t.get("state")!="ready" or not t.get("test_path"): blockers.append("executable test not mapped")
        if a.get("roadmap_id") in queued: blockers.append("assignment already queued or completed")
        if a.get("roadmap_id") not in supported: blockers.append("unsupported runner assignment")
        if not set(a.get("dependencies",[]))<=passed: blockers.append("dependencies not passed")
        if r.get("blocker"): blockers.append(r["blocker"])
        result.append({"id":r["id"],"eligible":not blockers,"blockers":blockers})
    return result
def self_test():
    row={"id":"R","status":"ready","assignment":{"state":"ready","roadmap_id":"A"},"test":{"state":"ready","test_path":"testing/mobile.spec.cjs"}}
    assert evaluate([row],[{"id":"A"}],[])[0]["eligible"]
    assert not evaluate([row],[{"id":"A"}],[{"id":"A","state":"passed"}])[0]["eligible"]
    assert not evaluate([row],[],[])[0]["eligible"]
    assert not evaluate([dict(row,status="blocked")],[{"id":"A"}],[])[0]["eligible"]
def main():
    self_test()
    load=lambda name:json.loads((ROOT/name).read_text())
    rows=load("requirements.json")["requirements"]
    result=evaluate(rows,load("approved_roadmap.json"),load("assignment_queue.json"))
    print(json.dumps({"total":len(result),"eligible":sum(x["eligible"] for x in result),"records":result},indent=2))
if __name__=="__main__": main()
