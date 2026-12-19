"""Read-only cross-track execution planning. Dispatch requires a separate verified adapter."""
import json
from pathlib import Path
from program_orchestrator import plan
ROOT=Path(__file__).resolve().parent
def select(tasks, active_tracks=(), max_tracks=3):
    if not 1<=max_tracks<=5: raise ValueError("Invalid track limit")
    p=plan(tasks)
    by_id={t["id"]:t for t in tasks}
    selected=[]
    occupied=set(active_tracks)
    for key in p["ready_for_review"]:
        t=by_id[key]
        track=t.get("track")
        if track in occupied or len(selected)>=max_tracks: continue
        if track=="C" or t.get("requires_creative_approval"): continue
        selected.append({"id":key,"track":track,"mode":"review_only"})
        occupied.add(track)
    return {"selected":selected,"blocked":p["blocked"],"dispatch_enabled":False,
            "limits":{"max_tracks":max_tracks,"paid_services_allowed":False,"production_promotion_allowed":False}}
if __name__=="__main__":
    print(json.dumps(select(json.loads((ROOT/"program_backlog.json").read_text())["tasks"]),indent=2))
