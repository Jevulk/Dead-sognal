"""Select approved, implemented assignments only; never invent executable code."""
import json
from execution_guard import MAX_PENDING, status_blocked, validate_queue
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def plan(queue,roadmap,status,limit=2):
    if status.get("milestone",{}).get("ready"):
        return [],"milestone_pause"
    if status_blocked(status) or validate_queue(queue,roadmap):
        return [],"blocked"
    if any(t["state"]=="pending" for t in queue):
        return [],"pending"
    done={t["id"] for t in queue if t["state"]=="passed"}
    eligible=[t for t in roadmap if t["id"] not in done and set(t.get("requires",[]))<=done]
    return sorted(eligible,key=lambda t:(t["priority"],t["id"]))[:max(0,min(MAX_PENDING,limit))],"ready" if eligible else "roadmap_exhausted"
def main():
    from validate_requirements import report
    coverage=report()
    print(json.dumps({"requirements_coverage":coverage}))
    if coverage["errors"]:
        raise SystemExit("Requirements trace integrity failure")
    # Existing approved roadmap remains eligible; draft registry entries are never enqueued.
    q=ROOT/"development/assignment_queue.json"
    queue=json.loads(q.read_text())
    roadmap=json.loads((ROOT/"development/approved_roadmap.json").read_text())
    status=json.loads((ROOT/"development/status.json").read_text())
    selected,state=plan(queue,roadmap,status)
    print(json.dumps({"state":state,"selected":[t["id"] for t in selected]}))
    if selected:
        q.write_text(json.dumps(queue+[dict(t,state="pending") for t in selected],indent=2))
if __name__=="__main__": main()
