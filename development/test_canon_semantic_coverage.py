import unittest
from validate_canon_sync import validate_semantic_queue

class SemanticCoverage(unittest.TestCase):
    def setUp(self):
        self.registry = {"requirements": [{"id": "A", "source_clause": "approved clause"}]}
        self.row = {"id": "A", "canonDisposition": "no_conflict_identified_in_initial_clause_review"}
        self.queue = {"registryBlob": "rev", "items": [self.row]}
    def check(self):
        return validate_semantic_queue(self.registry, self.queue, "rev", "approved clause")
    def test_initial_review_not_closure(self):
        self.assertIn("semantic_review:A", self.check()[1])
    def test_stale_revision(self):
        self.queue["registryBlob"] = "old"
        self.assertIn("semantic_queue_revision", self.check()[1])
    def test_duplicate(self):
        self.queue["items"].append(self.row.copy())
        self.assertTrue(self.check()[0])
    def test_unknown(self):
        self.row["id"] = "B"
        self.assertTrue(self.check()[0])
    def test_missing_evidence(self):
        self.row["canonDisposition"] = "verified"
        self.assertTrue(self.check()[0])
    def test_complete_evidence(self):
        self.row.update(canonDisposition="verified", closureEvidence=dict(source_reference="source", approval_reference="approval", reviewer="reviewer", downstream_review="review", registry_blob="rev"))
        self.assertEqual(self.check(), ([], [], []))
    def test_literal_gap_is_diagnostic(self):
        self.registry["requirements"][0]["source_clause"] = "decomposed"
        self.assertEqual(self.check()[2], ["A"])

    def test_missing_queue_requirement(self):
        self.queue["items"] = []
        self.assertIn("Missing semantic queue requirement: A", self.check()[0])
