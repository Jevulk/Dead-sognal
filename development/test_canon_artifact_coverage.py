import unittest
from validate_canon_sync import REQUIRED_ARTIFACTS, validate_artifacts

class ArtifactCoverageTests(unittest.TestCase):
    def baseline(self):
        return [{"id": key, "status": "pending", "evidence": None} for key in sorted(REQUIRED_ARTIFACTS)]

    def test_pending_baseline(self):
        errors, pending = validate_artifacts(self.baseline())
        self.assertFalse(errors)
        self.assertEqual(len(pending), 15)

    def test_missing_category(self):
        self.assertTrue(validate_artifacts(self.baseline()[1:])[0])

    def test_duplicate_category(self):
        rows = self.baseline()
        self.assertTrue(validate_artifacts(rows + [rows[0]])[0])

    def test_invalid_status(self):
        rows = self.baseline()
        rows[0]["status"] = "done"
        self.assertTrue(validate_artifacts(rows)[0])

    def test_unresolved_evidence(self):
        rows = self.baseline()
        rows[0].update(status="verified", evidence={"closure_review": "reviewed", "remaining": ["unresolved"]})
        self.assertTrue(validate_artifacts(rows)[0])

    def test_missing_closure_review(self):
        rows = self.baseline()
        rows[0].update(status="verified", evidence={"source": "example"})
        self.assertTrue(validate_artifacts(rows)[0])

    def test_valid_closure(self):
        rows = self.baseline()
        for row in rows:
            row.update(status="verified", evidence={"closure_review": "test fixture", "remaining": []})
            if row["id"] in ("atlas","game_map","command_center"):
                row["evidence"].update(geography_revision="fixture-revision", semantic_geography_review="fixture", rendered_view_verification="fixture", publication_verification="fixture")
        self.assertEqual(validate_artifacts(rows), ([], []))

if __name__ == "__main__":
    unittest.main()

class MissionInventoryTests(unittest.TestCase):
    def test_approved_inventory_is_complete_without_claiming_scene_closure(self):
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parent
        continuity = json.loads((root / "mission_continuity.json").read_text())
        geography = json.loads((root / "ashford_geography.json").read_text())
        by_id = {m["id"]: m for m in continuity["missions"]}
        self.assertEqual(len(by_id), len(continuity["missions"]))
        self.assertTrue(set(range(1, 19)) <= by_id.keys())
        self.assertEqual(continuity["geography"]["revision"], geography["atlas"]["geographyRevision"])
        historical = {r["atlasScene"]: r for r in geography["atlas"]["sceneRoutes"]}
        for mid in range(2, 10):
            record = by_id[mid]
            evidence = record["historicalAtlasReference"]
            self.assertEqual(evidence["pins"], historical[evidence["atlasScene"]]["pins"])
            self.assertIn("reference only", evidence["status"])
            self.assertEqual(record["objectiveReview"]["status"], "pending_scene_level_verification")
            for event in record["objectiveReview"]["recoveredEventInventory"]["events"]:
                self.assertIsNone(event["objectiveText"])
        self.assertEqual(by_id[11]["season"], "fall")
        self.assertFalse(by_id[11]["homeReturnAfter"])
        self.assertIn("neighbor care approved", by_id[10]["verification"])

class HavenFleetNamingTests(unittest.TestCase):
    def test_approved_fleet_identity_and_original_dialogue_speakers(self):
        import json, csv
        from pathlib import Path
        root = Path(__file__).resolve().parent
        manifest = json.loads((root / "canon_sync_manifest.json").read_text())
        fleet = manifest["havenFleet"]
        names = {m["id"]: m["name"] for m in fleet["machines"]}
        self.assertEqual(names, {"HW-1047":"Watcher","HR-3121":"Responder","HB-7780":"Breaker","HG-4168":"Guardian"})
        self.assertEqual(len(set(names.values())), len(names))
        self.assertNotIn("Tracker", names.values())
        self.assertEqual(next(m for m in fleet["machines"] if m["id"]=="HR-3121")["replaces"], "Tracker")
        with (root / "dialogue_reconciled.csv").open(newline="", encoding="utf-8") as f:
            rows = {r["index"]: r for r in csv.DictReader(f)}
        for idx in ["33","34","49","50","52","54","56"]:
            self.assertEqual(rows[idx]["Speaker"], "Watcher")
            self.assertEqual(rows[idx]["Approval"], "Approved")
        trace = json.loads((root / "decision_traceability.json").read_text())
        decisions = {d["id"]:d for d in trace["decisions"]}
        self.assertEqual(decisions["DEC-014"]["superseded_by"], fleet["decision"])
        self.assertEqual(decisions[fleet["decision"]]["supersedes"], "DEC-014")
        self.assertEqual(set(decisions[fleet["decision"]]["requirement_ids"]), {"DS-HAVEN-FLEET-01","DS-HAVEN-FLEET-02","DS-HAVEN-FLEET-03"})

class OpeningSceneEvidenceTests(unittest.TestCase):
    def test_source_recovery_is_not_scene_approval_or_runtime_verification(self):
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parent
        missions = {m["id"]:m for m in json.loads((root/"mission_continuity.json").read_text())["missions"]}
        expected = {4:5,5:4,6:4,7:6,8:7}
        literals = []
        handoffs = []
        for mid,n in expected.items():
            review = missions[mid]["objectiveReview"]
            self.assertEqual(review["status"],"pending_scene_level_verification")
            rows = review["sceneCoverage"]
            self.assertEqual(len(rows),n)
            self.assertEqual(len({r["evidenceId"] for r in rows}),n)
            for row in rows:
                self.assertEqual(row["source"],missions[mid]["source"])
                self.assertIn("pending",row["approvalStatus"])
                self.assertEqual(row["implementationStatus"],"not verified")
                self.assertEqual(row["testStatus"],"not executed")
                self.assertTrue(row["sourceAction"])
                if mid == 5:
                    self.assertIn("direction anchor only",row["boundaryStatus"])
                if row["objectiveText"] is not None:
                    literals.append(row["objectiveText"])
            handoffs.extend(review["sourceHandoffs"])
        self.assertEqual(literals,["Finish the service route"])
        self.assertEqual(handoffs,[
            {"to":5,"objectiveText":"Reach the Mercer residence"},
            {"to":7,"objectiveText":"Find the Route 12 dispatch record"},
            {"to":9,"objectiveText":"Compare the corrected intake list with Claire’s handoff"}])

class RemainingMissionEvidenceTests(unittest.TestCase):
    def test_all_missions_have_partial_evidence_and_restored_lines(self):
        import json,csv
        from pathlib import Path
        root=Path(__file__).resolve().parent
        missions={m["id"]:m for m in json.loads((root/"mission_continuity.json").read_text())["missions"]}
        with (root/"dialogue_reconciled.csv").open(newline="",encoding="utf-8") as f:
            rows=list(csv.DictReader(f))
        by_id={int(r["index"]):r for r in rows}
        self.assertEqual(len(rows),len(by_id))
        for mid in range(2,19):
            review=missions[mid]["objectiveReview"]
            self.assertTrue(review["sceneCoverage"],mid)
            self.assertEqual(review["status"],"pending_scene_level_verification")
            for e in review["sceneCoverage"]:
                for rid in e.get("dialogueRows",[]):
                    self.assertEqual(int(by_id[rid]["Mission"]),mid)
        self.assertTrue(all(by_id[i]["Approval"]=="Working line" for i in range(103,126)))
        self.assertTrue(all(by_id[i]["Approval"]=="Draft" for i in range(126,130)))
        self.assertEqual(by_id[148]["Line"],"Jack, come on. We don't want to be late.")
        self.assertEqual([(by_id[i]["Speaker"],by_id[i]["Line"]) for i in range(149,155)],[
            ("Jack","You could've walked away."),("Guardian","Civilian survival remained the priority."),
            ("Jack","Even if it meant losing yourself?"),("Guardian","Yes."),
            ("Jack","Then help me find my family."),("Guardian","I will.")])
        self.assertTrue(all(by_id[i]["Approval"]=="Approved" for i in range(148,155)))
        self.assertFalse(missions[11]["homeReturnAfter"])
        self.assertEqual(missions[12]["route"][0],"Mercer residence")
        self.assertIn("unresolved",missions[11]["objectiveReview"]["reconciliationNotes"][1])

class MissionGeographyReviewTests(unittest.TestCase):
    def test_geographic_review_distinguishes_legacy_and_current_routes(self):
        import json
        from pathlib import Path
        root=Path(__file__).resolve().parent
        g=json.loads((root/"ashford_geography.json").read_text())
        c=json.loads((root/"mission_continuity.json").read_text())
        review=c["geography"]["missionRouteReview"]
        self.assertEqual(review["sourceRevision"],g["atlas"]["geographyRevision"])
        self.assertEqual(review["activeScaleCandidatesSquareMiles"],[24,48])
        rows={r["mission"]:r for r in review["missions"]}
        self.assertEqual(set(rows),set(range(1,20)))
        for mid in (11,12,15):
            self.assertEqual(rows[mid]["currentPins"],[])
        self.assertIsNone(rows[11]["legacyAtlasScene"])
        self.assertIsNone(rows[12]["legacyAtlasScene"])
        for r in rows.values():
            self.assertIsNone(r["physicalDistance"])
            self.assertIsNone(r["travelTime"])
            self.assertIsNone(r["mandatoryCrossingCount"])
        for r in g["approvedRouteTopology"]:
            self.assertEqual(rows[r["mission"]]["currentPins"],r["pins"])
        self.assertEqual(len(rows[17]["legs"]),5)
        self.assertTrue(all(x["waypointReference"] for x in rows[17]["legs"]))
        self.assertEqual([x["waypointReference"] for x in rows[18]["legs"]],
                         ["Home Rail","Rail Interchange",None,None])

class MissionAcceptanceTraceTests(unittest.TestCase):
    def test_mission_specific_drafts_and_negative_controls(self):
        import copy,json
        from pathlib import Path
        from validate_requirements import validate_mission_acceptance
        p=Path(__file__).resolve().parent
        rows=json.loads((p/"requirements.json").read_text())["requirements"]
        base=json.loads((p/"baseline_priority_audit.json").read_text())["requirements"]
        jobs=json.loads((p/"program_backlog.json").read_text())["tasks"]
        trace=json.loads((p/"mission_acceptance_trace.json").read_text())
        master=(p/"MASTER_DESIGN_V4_SUPPLEMENT.md").read_text()
        self.assertEqual(len(trace["new_requirements"]),16)
        self.assertEqual(validate_mission_acceptance(rows,base,jobs,trace,master),[])
        altered=copy.deepcopy(rows)
        r=next(x for x in altered if x["id"]=="DS-MISSION-M18-03")
        r["status"]="verified"
        self.assertTrue(validate_mission_acceptance(altered,base,jobs,trace,master))
        missing=[x for x in jobs if x["id"]!="ENG-DS-MISSION-M02-01"]
        self.assertTrue(validate_mission_acceptance(rows,base,missing,trace,master))
        altered=copy.deepcopy(trace);altered["missions"][0]["test_ids"]=[]
        self.assertTrue(validate_mission_acceptance(rows,base,jobs,altered,master))

class AssetSourceReconciliationTests(unittest.TestCase):
    def test_exact_emblems_and_release_holds(self):
        import json
        from pathlib import Path
        root=Path(__file__).resolve().parent
        trace=json.loads((root/"asset_artifact_trace.json").read_text())
        emblems={x["file"]:x for x in trace["emblems"]}
        self.assertEqual({k:v["sha256"] for k,v in emblems.items()},{
            "art/haven-emblem-approved.jpeg":"d89321de2f8deffcf0ac8ed030c22a3bab293237fa67c36448fdb6618835aea8",
            "art/ascended-emblem-approved.jpeg":"75ba0847bbccaa46f8c58a2b9524868bc31f7def351bf735b7d53049546ea806"})
        self.assertTrue(all("owner-private" in x["notes"] for x in emblems.values()))
        self.assertEqual(len(trace["fleet"]),4)
        self.assertTrue(all("markings superseded" in x["status"] for x in trace["fleet"]))
        self.assertTrue(all("draft" in x["status"] or "historical" in x["status"] for x in trace["materials"]))
        sponsor=json.loads((root.parent/"sponsorship/project_plan.json").read_text())
        self.assertEqual(sponsor["budget_usd"],0)
        self.assertIn("release unverified",sponsor["asset_reconciliation"]["status"])
        self.assertTrue(all(next(t for t in sponsor["tasks"] if t["id"]==k)["status"]=="open" for k in ["D09","E16","F06","F07"]))
