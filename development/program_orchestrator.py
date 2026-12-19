"""Read-only program coordination; never dispatch unapproved work."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def plan(tasks):
    ids={t["id"] for t in tasks}
    if len(ids)!=len(tasks): raise ValueError("Duplicate task IDs")
    done={t["id"] for t in tasks if t["status"] in ("verified","completed")}
    rank={"D":0,"B":1,"A":2,"C":3,"E":4}
    ready=[]; blocked=[]
    for t in tasks:
        deps=set(t.get("requires",[]))
        if not deps<=ids: raise ValueError("Unknown dependencies: "+t["id"])
        if t["id"] in done: continue
        missing=sorted(deps-done)
        if missing or t["status"]=="blocked":
            blocked.append({"id":t["id"],"missing":missing,"status":t["status"]})
        elif t["status"] in ("open","planned","ongoing"):
            ready.append(t)
    ready.sort(key=lambda t:(t.get("priority","P2"),rank.get(t.get("track"),9),t.get("sequence",999),t["id"]))
    return {"ready_for_review":[t["id"] for t in ready],"blocked":blocked,"by_track":{k:[t["id"] for t in ready if t.get("track")==k] for k in rank}}
if __name__=="__main__":
    print(json.dumps(plan(json.loads((ROOT/"program_backlog.json").read_text())["tasks"]),indent=2))
