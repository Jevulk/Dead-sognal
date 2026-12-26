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
