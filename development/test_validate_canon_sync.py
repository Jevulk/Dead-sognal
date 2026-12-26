import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from validate_canon_sync import report, REQUIRED_ARTIFACTS

class CanonSyncTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.d = self.root / "development"
        self.d.mkdir()
        self.master = self.d / "master.md"
        self.master.write_text("Hawthorne Dam")
        self.registry = {"source_blob": subprocess.check_output(["git","hash-object",str(self.master)],text=True).strip(),"requirements":[{"id":"R1"}]}
        self.trace = {"decisions":[{"id":"D1","requirement_ids":["R1"]}]}
        self.manifest = {"canonical_master":"development/master.md","requirements":"development/requirements.json","decision_registry":"development/trace.json","gate_status":"closed","artifacts":[{"id": key, "status":"verified", "evidence":{"closure_review":"test fixture","remaining":[]}} for key in sorted(REQUIRED_ARTIFACTS)],"canonical_terms":[{"approved":"Hawthorne Dam","obsolete":["Mercer Dam"]}]}
    def check(self):
        for asset in self.manifest["artifacts"]:
            if asset["id"] in ("atlas","game_map","command_center") and asset.get("evidence"):
                asset["evidence"].update({"geography_revision":"fixture-revision","semantic_geography_review":"fixture","rendered_view_verification":"fixture","publication_verification":"fixture"})
        for name,obj in [("requirements.json",self.registry),("trace.json",self.trace),("canon_sync_manifest.json",self.manifest)]:
            (self.d/name).write_text(json.dumps(obj))
        blob = subprocess.check_output(["git", "hash-object", str(self.d / "requirements.json")], text=True).strip()
        queue = {"registryBlob": blob, "items": [{"id": "R1", "canonDisposition": "verified", "closureEvidence": {"source_reference": "fixture", "approval_reference": "fixture", "reviewer": "fixture", "downstream_review": "fixture", "registry_blob": blob}}]}
        (self.d / "semantic_review_queue.json").write_text(json.dumps(queue))
        return report(self.root)
    def revision(self):
        self.trace["decisions"][0]["superseded_by"]="D2"
        self.trace["decisions"].append({"id":"D2","supersedes":"D1","revision_approval":{"status":"approved","reference":"test fixture","approved_by_user":True},"impact_assessment":"fixture","affected_artifacts":["atlas","game_map"],"requirement_ids":["R1"]})
    def test_authorized_revision(self):
        self.revision()
        self.assertTrue(self.check()["ready"])
    def test_unauthorized_revision(self):
        self.revision()
        self.trace["decisions"][1]["revision_approval"]["approved_by_user"]=False
        self.assertFalse(self.check()["ready"])
    def test_missing_impact(self):
        self.revision()
        del self.trace["decisions"][1]["impact_assessment"]
        self.assertFalse(self.check()["ready"])
    def test_missing_reciprocal_link(self):
        self.revision()
        del self.trace["decisions"][0]["superseded_by"]
        self.assertFalse(self.check()["ready"])
    def test_valid(self):
        self.assertTrue(self.check()["ready"])
    def test_stale_master(self):
        self.master.write_text("changed")
        self.assertIn("Master version mismatch",self.check()["errors"])
    def test_duplicate(self):
        self.registry["requirements"].append({"id":"R1"})
        self.assertIn("Duplicate requirement IDs",self.check()["errors"])
    def test_broken_trace(self):
        self.trace["decisions"][0]["requirement_ids"]=["missing"]
        self.assertFalse(self.check()["ready"])
    def test_missing_evidence(self):
        self.manifest["artifacts"][0]["evidence"]=None
        self.assertIn("Invalid gate closure",self.check()["errors"])
    def test_open_gate(self):
        self.manifest["gate_status"]="open"
        self.manifest["artifacts"][0]["status"]="pending"
        self.assertFalse(self.check()["ready"])
        self.assertFalse(self.check()["errors"])
    def test_obsolete_name(self):
        self.master.write_text("Mercer Dam")
        self.assertTrue(any("Obsolete terminology" in e for e in self.check()["errors"]))
if __name__ == "__main__":
    unittest.main()
