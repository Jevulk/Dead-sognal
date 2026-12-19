"""Fail closed for requirements readiness; inventory coverage is not semantic coverage."""
import json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def report():
    d=json.loads((ROOT/"development/requirements.json").read_text())
    rows=d["requirements"]
    errors=[]
    ids=set()
    blob=subprocess.check_output(["git","hash-object",str(ROOT/"development/MASTER_DESIGN_V4_SUPPLEMENT.md")],text=True).strip()
    if blob!=d["source_blob"]: errors.append("Design source changed; reconcile inventory")
    for r in rows:
        if r["id"] in ids: errors.append("Duplicate "+r["id"])
        ids.add(r["id"])
        if not r.get("source_clause") or not r.get("assignment",{}).get("id") or not r.get("test",{}).get("id"): errors.append("Missing trace "+r["id"])
        if r["status"] in ("ready","implemented","verified","released"):
            for k in ("actor","trigger","preconditions","behavior","prohibited","edge_cases","persistence","performance","milestone","epic","feature","acceptance"):
                if not r.get(k): errors.append("Missing "+k+" "+r["id"])
            if r.get("blocker") or r["assignment"]["state"]=="draft" or r["test"]["state"]=="draft": errors.append("Unresolved readiness "+r["id"])
        if r["status"] in ("verified","released") and not r.get("evidence"): errors.append("Missing evidence "+r["id"])
    # Check both ends of the campaign trace without promoting gameplay status.
    folder=ROOT/"development"
    tasks=json.loads((folder/"program_backlog.json").read_text())["tasks"]
    baseline=json.loads((folder/"baseline_priority_audit.json").read_text())["requirements"]
    known=ids|{item["id"] for item in baseline}
    design=(folder/"MASTER_DESIGN_V4_SUPPLEMENT.md").read_text()
    tests=(ROOT/"testing/mobile.spec.cjs").read_text()
    linked={item["id"]:item for item in tasks if item["id"].startswith("ENG-DS-REFUGE-")}
    expected=set()
    for row in rows:
        key=row["id"]
        if not key.startswith("DS-REFUGE-"): continue
        assignment=row.get("assignment",{})
        test=row.get("test",{})
        job="ENG-"+key
        expected.add(job)
        task=linked.get(job,{})
        if ("### "+key+" · ") not in design or row["source_clause"] not in design:
            errors.append("Missing design clause "+key)
        if not row.get("parents") or not set(row["parents"])<=known:
            errors.append("Invalid parent "+key)
        if assignment.get("id")!=job or task.get("requirement")!=key or task.get("test_id")!="TEST-"+key or test.get("id")!="TEST-"+key:
            errors.append("Broken assignment or test "+key)
        if not row.get("acceptance") or task.get("acceptance")!=row.get("acceptance") or test.get("expected")!=row.get("acceptance"):
            errors.append("Acceptance mismatch "+key)
        if task.get("requires")!=assignment.get("dependencies") or not set(task.get("requires",[]))<=linked.keys():
            errors.append("Dependency mismatch "+key)
        if test.get("partial_automation") and ("test('TEST-"+key+" |") not in tests:
            errors.append("Missing mobile case "+key)
    if expected!=set(linked) or len(expected)<11 or len({t["id"] for t in tasks})!=len(tasks):
        errors.append("Missing, duplicate or orphan Refuge backlog records")
    ready=not errors and d["baseline_pdf"]["status"]=="reconciled" and d["semantic_review"]=="complete" and all(r["status"]!="blocked" for r in rows)
    return {"inventory":len(rows),"draft_assignments":sum(r["assignment"]["state"]=="draft" for r in rows),"draft_tests":sum(r["test"]["state"]=="draft" for r in rows),"baseline":d["baseline_pdf"]["status"],"semantic_review":d["semantic_review"],"ready":ready,"errors":errors}
if __name__=="__main__":
    result=report()
    print(json.dumps(result,indent=2))
    sys.exit(1 if result["errors"] or ("--require-ready" in sys.argv and not result["ready"]) else 0)
