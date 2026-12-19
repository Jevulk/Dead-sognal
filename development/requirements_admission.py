"""Conservative requirements-to-test admission report; no automatic code generation."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def evaluate(rows,roadmap,queue):
    supported={x["id"] for x in roadmap}
    passed={x["id"] for x in queue if x["state"]=="passed"}
    result=[]
    for r in rows:
        a=r.get("assignment",{})
        t=r.get("test",{})
        blockers=[]
        if r.get("status")!="ready": blockers.append("requirement not engineering-ready")
        if a.get("state")!="ready": blockers.append("assignment not approved")
        if t.get("state")!="ready" or not t.get("test_path"): blockers.append("executable test not mapped")
        if a.get("roadmap_id") not in supported: blockers.append("unsupported runner assignment")
        if not set(a.get("dependencies",[]))<=passed: blockers.append("dependencies not passed")
        if r.get("blocker"): blockers.append(r["blocker"])
        result.append({"id":r["id"],"eligible":not blockers,"blockers":blockers})
    return result
def main():
    load=lambda name:json.loads((ROOT/name).read_text())
    rows=load("requirements.json")["requirements"]
    result=evaluate(rows,load("approved_roadmap.json"),load("assignment_queue.json"))
    print(json.dumps({"total":len(result),"eligible":sum(x["eligible"] for x in result),"records":result},indent=2))
if __name__=="__main__": main()
