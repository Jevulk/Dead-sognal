"""Refresh the command center snapshot from local checked-out repository data."""
import json,re,csv,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
names=["design_review_tracker","requirements","program_backlog","assignment_queue","status","approved_roadmap","baseline_priority_audit","release_registry"]
data={n:json.loads((root/(n+".json")).read_text()) for n in names}
p=root/"command_center.html"
s=p.read_text()
payload=json.dumps(data,ensure_ascii=False).replace("<",r"\u003c")
s,n=re.subn(r'(<script id="data" type="application/json">).*?(</script>)',lambda m:m[1]+payload+m[2],s,flags=re.S)
assert n==1
p.write_text(s)
print("Command center refreshed")

# Refresh the four-tab dashboard from the same checkout.
u=root/"unified_command_center.html"
html=u.read_text()
pattern=r'(<script type="application/json" id="data">)(.*?)(</script>)'
match=re.search(pattern,html,re.S)
assert match, "Unified dashboard data block missing"
d=json.loads(match[2])
d["game"]["status"]=data["status"]
# Keep all tabs' backlog views on the same repository source, including blocked execution drafts.
tasks=data["program_backlog"]["tasks"]
for area,tracks in (("game",{"A","E"}),("design",{"B","C"}),("automation",{"D"})):
    d[area]["tasks"]=[t for t in tasks if t.get("track") in tracks]
d["design"]["mission_acceptance_trace"]=json.loads((root/"mission_acceptance_trace.json").read_text())

d["automation"]["policy"]=data["program_backlog"]["operating_model"]
d["automation"]["execution"]=data["status"].get("execution",{})
d["automation"]["runner"]=data["status"].get("runner",{})
d["design"]["reviews"]=data["design_review_tracker"]["items"]
d["design"]["requirements"]=data["requirements"]["requirements"]
d["design"]["semantic_review"]=data["requirements"]["semantic_review"]
d["design"]["approved_decisions"]=data["requirements"].get("approved_decisions",[])
d["design"]["reconciliation"]=json.loads((root/"canon_sync_manifest.json").read_text())
# Derived storyboard; no independent creative baseline.
sources=["mission_continuity.json","dialogue_reconciled.csv","MASTER_DESIGN_V4_SUPPLEMENT.md","ashford_geography.json","decision_traceability.json","requirements.json","ASSET_CANON_REGISTER.md","canon_sync_manifest.json","../sponsorship/project_plan.json","../sponsorship/CREATIVE_LOCK.md","mission_acceptance_trace.json","asset_artifact_trace.json","source_crosswalk_r38.json","baseline_priority_audit.json","STORYLINE_RECONCILIATION_R38.md","STORYLINE_RECONCILIATION_R39.md","STORYLINE_RECONCILIATION_R40.md","STORYLINE_RECONCILIATION_R41.md","STORYLINE_RECONCILIATION_R42.md","STORYLINE_RECONCILIATION_R43.md","STORYLINE_RECONCILIATION_R44.md","STORYLINE_RECONCILIATION_R45.md","STORYLINE_RECONCILIATION_R46.md","STORYLINE_RECONCILIATION_R47.md","STORYLINE_RECONCILIATION_R48.md","STORYLINE_RECONCILIATION_R49.md","STORYLINE_RECONCILIATION_R50.md"]
continuity=json.loads((root/sources[0]).read_text())
with (root/sources[1]).open(newline="",encoding="utf-8") as f:
    dialogue=list(csv.DictReader(f))
ids=sorted(set(int(x["Mission"]) for x in dialogue)|set(x["id"] for x in continuity["missions"]))
d["design"]["storyboard"]={"missions":[{"id":i,"continuity":next((x for x in continuity["missions"] if x["id"]==i),None),"dialogue":[x for x in dialogue if int(x["Mission"])==i]} for i in ids],"finale":continuity.get("finale"),"storylineReconciliationR37":continuity.get("storylineReconciliationR37"),"captivityToRecoveryReviewR39":continuity.get("captivityToRecoveryReviewR39"),"evidenceProvenanceR40":continuity.get("evidenceProvenanceR40"),"mission14RecoveryR41":continuity.get("mission14RecoveryR41"),"m20CausalContinuityR42":continuity.get("m20CausalContinuityR42"),"m20CausalContinuityR43":continuity.get("m20CausalContinuityR43"),"m20EvidenceDeductionR44":continuity.get("m20EvidenceDeductionR44"),"m20EvidenceProvenanceR45":continuity.get("m20EvidenceProvenanceR45"),"m20HelixResolutionR46":continuity.get("m20HelixResolutionR46"),"mission21RescueReconciliationR47":continuity.get("mission21RescueReconciliationR47"),"mission21RefinementsLockR48":continuity.get("mission21RefinementsLockR48"),"mission21PhysicalReviewR49":continuity.get("mission21PhysicalReviewR49"),"mission21PhysicalLockR50":continuity.get("mission21PhysicalLockR50"),"sourceCrosswalkR38":json.loads((root/"source_crosswalk_r38.json").read_text())["summary"],"knowledgeGates":continuity.get("knowledgeGates"),"sourceHashes":{s:hashlib.sha256((root/s).read_bytes()).hexdigest() for s in sources},"status":"Partial source coverage; not approved complete design or release clearance"}
d["proposal"]=json.loads((root.parent/"sponsorship/project_plan.json").read_text())
d["game"]["milestones"]=data["release_registry"].get("milestones",d["game"]["milestones"])
payload=json.dumps(d,ensure_ascii=False).replace("<",r"\u003c")
html,n=re.subn(pattern,lambda m:m[1]+payload+m[3],html,flags=re.S)
assert n==1
html=re.sub(r'Production v[0-9.]+(?=</p>)',lambda m:"Production "+data["status"]["production"],html)
u.write_text(html)
assert json.loads(re.search(pattern,u.read_text(),re.S)[2])==d
print("Unified dashboard refreshed")
