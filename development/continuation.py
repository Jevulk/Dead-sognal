"""Decide whether another bounded development batch is warranted."""
import json, pathlib
from execution_guard import status_blocked, validate_queue
ROOT=pathlib.Path(__file__).resolve().parent.parent
def decide(queue,roadmap,status,remaining):
    if remaining<=0: return "budget_exhausted"
    if status.get("milestone",{}).get("ready"): return "milestone_pause"
    if status_blocked(status) or validate_queue(queue,roadmap): return "blocked"
    if any(t["state"]=="pending" for t in queue): return "continue"
    done={t["id"] for t in queue if t["state"]=="passed"}
    if any(t["id"] not in done and set(t.get("requires",[]))<=done for t in roadmap): return "continue"
    return "roadmap_exhausted"
def self_test():
    a={"id":"cache-checkpoint","priority":1,"requires":["cache-reward","cache-feedback"],"requirement":"Checkpoint"}
    q=[{"id":i,"state":"passed"} for i in ("cache-reward","cache-feedback")]
    r=[a]
    assert decide(q,r,{},1)=="continue"
    assert decide(q,r,{},0)=="budget_exhausted"
    assert decide(q,r,{"milestone":{"ready":True}},1)=="milestone_pause"
    assert decide(q,r,{"execution":{"state":"blocked"}},1)=="blocked"
    assert decide(q,r,{"candidate":{"verification":"failed"}},1)=="blocked"
    assert decide(q,[],{},1)=="roadmap_exhausted"
    assert decide([{"id":"cache-reward","state":"failed"}],r,{},1)=="blocked"
if __name__=="__main__":
    import sys
    self_test()
    load=lambda name:json.loads((ROOT/"development"/name).read_text())
    print(decide(load("assignment_queue.json"),load("approved_roadmap.json"),load("status.json"),int(sys.argv[1]) if len(sys.argv)>1 else 1))
