"""R37/R38 source-level guard; not proof of production gameplay or publication."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
def validate(root=ROOT):
    read=lambda p: json.loads((root/p).read_text())
    master=(root/"MASTER_DESIGN_V4_SUPPLEMENT.md").read_text()
    c=read("mission_continuity.json")
    l=c["storylineReconciliationR37"]
    e={x["id"]:x for x in l["evidence"]}
    s=l["continuation"]
    expected=["transport","ambush","reversal","video","reflection","wall","rescue","origin","prepare","dominion","site-zero","defense","recovery"]
    assert list(e)==["E01","E02","E03","E04","E05","E06","E07"]
    assert len(e)==len(l["evidence"])
    assert all(all(x[k] for k in ("object","acquisition","knowledge","prohibited","source")) for x in e.values())
    assert e["E05"]["id"]!=e["E06"]["id"]
    assert "No Claire video" in e["E05"]["prohibited"]
    assert "dated survival" in s[3]["outcome"].lower()
    if "m20CausalContinuityR43" in c:
        assert e["E06"]["physicalDeliveryMedium"] is None and e["E06"]["concealmentMethod"]=="Routine research archive" and "independently" in e["E06"]["physicalRelationToTransportRecorder"]
    else:
        assert all(e["E06"][k] is None for k in ("physicalDeliveryMedium","concealmentMethod","physicalRelationToTransportRecorder"))
    assert e["E05"]["exactProductionRecord"] is None
    assert [x["id"] for x in s]==expected
    assert [x["order"] for x in s]==list(range(1,len(s)+1))
    assert [s[i]["evidence"] for i in (0,3,5)]==["E05","E06","E07"]
    assert "forced medical procedures" in s[1]["outcome"] and "recording retrieval" in s[1]["guard"]
    assert "Claire's earlier sabotage" in s[2]["outcome"] and "unintentionally" in s[2]["outcome"]
    assert "No deliberate rescue" in s[2]["guard"]
    assert "Only successful deduction" in s[5]["guard"]
    assert "Immediately" in s[6]["outcome"] and "Voss alive" in s[6]["outcome"]
    assert "separate from ORIGIN" in s[10]["outcome"]
    assert "two taps and light holds" in s[-1]["outcome"]
    assert c["finale"]["recoveryYears"] is None
    assert c["finale"]["historicalRecoveryReferenceYears"]==[2050,2053]
    assert "not re-locked" in c["finale"]["recoveryDateStatus"]
    assert "During Claire’s earlier machine interference" in e["E06"]["acquisition"]
    assert "20:12" in e["E01"]["acquisition"]
    assert [m["mission"] for m in l["missionCoverage"]]==list(range(1,22))
    assert [m["id"] for m in c["missions"]]==list(range(1,20))
    assert c["missions"][18]["year"]==2048
    assert any(x.get("mission")==11 and "trustworthy" in x["knowledge"] for x in c["knowledgeGates"]["rules"])
    assert any(x.get("mission")==13 and "betrays" in x["knowledge"] for x in c["knowledgeGates"]["rules"])
    g=read("objectives/campaign.json")
    a=g["sourceBackedContinuation"]
    assert a["from"]=="M20-O01" and "not executable" in a["status"]
    assert [x["id"] for x in a["steps"]]==expected
    assert [x["requires"] for x in a["steps"]]==["M20-O01"]+expected[:-1]
    assert not any(x["mission"]>20 for x in g["nodes"])
    assert next(x for x in g["nodes"] if x["id"]=="M20-O01")["next"] is None
    r=read("requirements.json"); q=read("semantic_review_queue.json")
    rows={x["id"]:x for x in r["requirements"]}; jobs={x["id"]:x for x in read("program_backlog.json")["tasks"]}
    for key in ("DS-REFUGE-07","DS-REFUGE-08","DS-REFUGE-09","DS-REFUGE-10","DS-REFUGE-11","DS-CAMPAIGN-006","DS-CAMPAIGN-007","DS-CAMPAIGN-008","DS-CAMPAIGN-009"):
        x=rows[key]
        assert x["source_clause"] in master and x["status"]=="blocked"
        assert next(t for t in q["items"] if t["id"]==key)["canonDisposition"]=="correction_committed_pending_verification"
        if key.startswith("DS-REFUGE"):
            t=jobs["ENG-"+key]
            assert x["source_clause"]==t["action"]==x["behavior"]
            assert x["acceptance"]==t["acceptance"]==x["test"]["expected"]
    assert "family remains missing" in rows["DS-REFUGE-07"]["source_clause"]
    assert "Hawthorne Dam" in jobs["ENG-DS-REFUGE-08"]["action"]
    assert "Voss is restrained alive" in rows["DS-REFUGE-09"]["source_clause"]
    assert "Refuge breakfast before" in rows["DS-REFUGE-11"]["source_clause"]
    assert "radio ending" not in rows["DS-EMOTION-03A-019"]["source_clause"]
    assert "radio ending" not in rows["DS-SETTLEMENT-08-029"]["source_clause"]
    assert "required M7 Eli encounter" in rows["DS-HUMAN-02-001"]["source_clause"]
    assert "required actual safe arrival" in rows["DS-HUMAN-02-005"]["source_clause"]
    assert "carrier handoff" not in rows["DS-M19-REPAIR-01"]["source_clause"]
    assert "medical transport identification" in rows["DS-M19-REPAIR-01"]["source_clause"]
    assert jobs["ENG-DS-AUDIO-04"]["acceptance"]==rows["DS-AUDIO-04"]["test"]["expected"]
    assert jobs["ENG-DS-PLAY-01"]["acceptance"]==rows["DS-PLAY-01"]["test"]["expected"]
    assert "approved adjacent coat hook" in rows["DS-CANON-DELTA-05"]["source_clause"]
    for key in ("DS-STORY-M20-01","DS-STORY-M20-02","DS-STORY-M20-03","DS-STORY-M20-04","DS-STORY-M20-05","DS-STORY-M21-01","DS-STORY-FINALE-01","DS-STORY-FINALE-02"):
        x=rows[key]; j=jobs["ENG-"+key]
        assert x["status"]==j["status"]=="blocked"
        assert x["source_clause"]==j["action"]==x["assignment"]["action"]
        assert x["source_clause"] in master
        assert x["acceptance"]==x["test"]["expected"]==j["acceptance"]
    assert read("canon_sync_manifest.json")["gate_status"]!="closed"
    assert "transport-record inspection only" in (root/"objectives/m20-recovery.js").read_text()
    assert "Separate from the medical transport evidence" in (root/"objectives/m20-encounter.js").read_text()
    assert "storylineReconciliationR37" in (root/"refresh_command_center.py").read_text()
    print("R37/R38 source continuity checks passed; production and publication remain open.")
if __name__=="__main__":
    validate()
