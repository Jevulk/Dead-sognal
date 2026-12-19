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
    ready=not errors and d["baseline_pdf"]["status"]=="reconciled" and d["semantic_review"]=="complete" and all(r["status"]!="blocked" for r in rows)
    return {"inventory":len(rows),"draft_assignments":sum(r["assignment"]["state"]=="draft" for r in rows),"draft_tests":sum(r["test"]["state"]=="draft" for r in rows),"baseline":d["baseline_pdf"]["status"],"semantic_review":d["semantic_review"],"ready":ready,"errors":errors}
if __name__=="__main__":
    result=report()
    print(json.dumps(result,indent=2))
    sys.exit(1 if result["errors"] or ("--require-ready" in sys.argv and not result["ready"]) else 0)
