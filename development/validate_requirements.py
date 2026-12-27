"""Fail closed for requirements readiness; inventory coverage is not semantic coverage."""
import json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def validate_mission_acceptance(registry, baseline, tasks, trace, master):
    """Validate trace integrity, explicitly not gameplay acceptance."""
    errors=[]
    rows={x["id"]:x for x in registry}
    known=set(rows)|{x["id"] for x in baseline}
    jobs={x["id"]:x for x in tasks}
    missions=trace.get("missions",[])
    if sorted(x.get("mission") for x in missions)!=list(range(1,19)):
        errors.append("Mission acceptance coverage must contain M01–18 exactly once")
    for m in missions:
        keys=m.get("requirement_ids",[])
        if not keys or not set(keys)<=known or len(keys)!=len(set(keys)) or m.get("test_ids")!=["TEST-"+k for k in keys] or not m.get("gap") or m.get("execution")!="not verified":
            errors.append("Invalid mission acceptance trace M"+str(m.get("mission")))
    new={k for k in rows if k.startswith("DS-MISSION-")}
    if set(trace.get("new_requirements",[]))!=new or {k for k in jobs if k.startswith("ENG-DS-MISSION-")}!={"ENG-"+k for k in new}:
        errors.append("Missing or orphan mission requirements/assignments")
    for key in new:
        row=rows[key]; assignment=row.get("assignment",{}); test=row.get("test",{}); job=jobs.get("ENG-"+key,{})
        linked=[m["mission"] for m in missions if key in m.get("requirement_ids",[])]
        if linked!=[row.get("mission")] or not row.get("source_reference") or not row.get("source_clause") or row["source_clause"] not in master or not row.get("parents") or not set(row["parents"])<=known:
            errors.append("Broken mission source/parent trace "+key)
        if assignment.get("id")!="ENG-"+key or job.get("requirement")!=key or test.get("id")!="TEST-"+key or job.get("test_id")!=test.get("id") or row.get("acceptance")!=test.get("expected") or row.get("acceptance")!=job.get("acceptance") or not row.get("acceptance") or job.get("action")!=assignment.get("action") or job.get("requires")!=assignment.get("dependencies"):
            errors.append("Broken mission assignment/test trace "+key)
        if row.get("status")!="blocked" or not row.get("blocker") or assignment.get("state")!="draft" or test.get("state")!="draft" or row.get("evidence") or job.get("status")!="blocked":
            errors.append("Unverified mission work improperly promoted "+key)
    return errors

def report():
    d=json.loads((ROOT/"development/requirements.json").read_text())
    rows=d["requirements"]
    errors=[]
    ids=set()
    blob=subprocess.check_output(["git","hash-object",str(ROOT/"development/MASTER_DESIGN_V4_SUPPLEMENT.md")],text=True).strip()
    if blob!=d["source_blob"]: errors.append("Design source changed; reconcile inventory")
    # Canonical terminology must not regress in active design sources.
    for name in ("MASTER_DESIGN_V4_SUPPLEMENT.md", "requirements.json", "CANON_RECOVERY_M14_M18.md", "CANON_RECONCILIATION.md"):
        if "mercer dam" in (ROOT/"development"/name).read_text().lower():
            errors.append("Obsolete dam name in "+name)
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
    # Reject drift across campaign, engineering, acceptance and sponsor materials.
    sponsor=json.loads((ROOT/"sponsorship/project_plan.json").read_text())
    media={x["id"]:x.get("design_refs",[]) for x in sponsor["tasks"]}
    hunt={r["id"]:r for r in rows if r["id"].startswith("DS-HUNT-")}
    jobs={t["id"]:t for t in tasks if t["id"].startswith("ENG-DS-HUNT-")}
    if not {"DS-HUNT-%02d"%i for i in range(1,7)}<=hunt.keys() or set(jobs)!={"ENG-"+k for k in hunt}:
        errors.append("Incomplete pursuit inventory")
    for k,r in hunt.items():
        j=jobs.get("ENG-"+k,{})
        clause=design.partition("### "+k+" · ")[2].split("\n### ")[0]
        refs={m for m,keys in media.items() if k in keys}
        if not (r["source_clause"] in clause and r["source_clause"]==j.get("action")==r["assignment"]["action"]
                and r["acceptance"] in clause and r["acceptance"]==j.get("acceptance")==r["test"]["expected"]
                and r["assignment"]["id"]=="ENG-"+k and j.get("requirement")==k
                and j.get("test_id")==r["test"]["id"]=="TEST-"+k and j.get("code_target")
                and j.get("requires")==r["assignment"]["dependencies"] and set(j["requires"])<=jobs.keys()
                and refs and refs==set(j.get("media_tasks",[])) and set(r["parents"])<=known):
            errors.append("Broken pursuit trace "+k)
        if r["test"].get("partial_automation") and "TEST-"+k not in (ROOT/"testing/pursuit.cjs").read_text():
            errors.append("Missing pursuit case "+k)
    if any(k not in hunt for keys in media.values() for k in keys if k.startswith("DS-HUNT-")):
        errors.append("Orphan pursuit material")
    trace=json.loads((folder/"mission_acceptance_trace.json").read_text())
    errors.extend(validate_mission_acceptance(rows,baseline,tasks,trace,design))
    from validate_scene_recovery import validate_scene_recovery
    import csv
    continuity=json.loads((folder/"mission_continuity.json").read_text())
    semantic_queue=json.loads((folder/"semantic_review_queue.json").read_text())
    with (folder/"dialogue_reconciled.csv").open(newline="",encoding="utf-8") as stream:
        dialogue=list(csv.DictReader(stream))
    errors.extend(validate_scene_recovery(rows,baseline,tasks,trace,continuity,dialogue,semantic_queue))
    from validate_late_mission_review import validate_late_review
    geography=json.loads((folder/"ashford_geography.json").read_text())
    errors.extend(validate_late_review(rows,tasks,trace,continuity,dialogue,geography,design,semantic_queue))
    from validate_canon_sync import report as canon_report
    canon = canon_report(ROOT)
    errors.extend(canon["errors"])
    ready=canon["ready"] and not errors and d["baseline_pdf"]["status"]=="reconciled" and d["semantic_review"]=="complete" and all(r["status"]!="blocked" for r in rows)
    return {"inventory":len(rows),"draft_assignments":sum(r["assignment"]["state"]=="draft" for r in rows),"draft_tests":sum(r["test"]["state"]=="draft" for r in rows),"baseline":d["baseline_pdf"]["status"],"semantic_review":d["semantic_review"],"ready":ready,"errors":errors}
if __name__=="__main__":
    result=report()
    print(json.dumps(result,indent=2))
    sys.exit(1 if result["errors"] or ("--require-ready" in sys.argv and not result["ready"]) else 0)
