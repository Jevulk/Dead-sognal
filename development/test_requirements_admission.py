import unittest
from requirements_admission import evaluate
class AdmissionTests(unittest.TestCase):
    def row(self):
        return {"id":"R1","status":"ready","assignment":{"state":"ready","roadmap_id":"a","dependencies":["p"]},"test":{"state":"ready","test_path":"testing/mobile.spec.cjs"}}
    def check(self,r):
        return evaluate([r],[{"id":"a"}],[{"id":"p","state":"passed"}])[0]
    def test_ready(self): self.assertTrue(self.check(self.row())["eligible"])
    def test_draft(self):
        r=self.row();r["status"]="draft";self.assertFalse(self.check(r)["eligible"])
    def test_missing_test(self):
        r=self.row();r["test"].pop("test_path");self.assertFalse(self.check(r)["eligible"])
    def test_unknown_assignment(self):
        r=self.row();r["assignment"]["roadmap_id"]="unknown";self.assertFalse(self.check(r)["eligible"])
    def test_dependency(self):
        r=self.row();r["assignment"]["dependencies"]=["missing"];self.assertFalse(self.check(r)["eligible"])
    def test_blocker(self):
        r=self.row();r["blocker"]="unresolved";self.assertFalse(self.check(r)["eligible"])
    def test_unapproved(self):
        r=self.row();r["assignment"]["state"]="draft";self.assertFalse(self.check(r)["eligible"])
if __name__=="__main__": unittest.main()
