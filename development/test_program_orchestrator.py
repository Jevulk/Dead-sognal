import unittest
from program_orchestrator import plan

class ProgramPlannerTests(unittest.TestCase):
    def task(self,id,track="D",status="open",requires=None,priority="P0"):
        return dict(id=id,track=track,status=status,requires=requires or [],priority=priority)
    def test_priority_and_parallel_tracks(self):
        p=plan([self.task("game","A"),self.task("req","B"),self.task("auto"),self.task("low",priority="P1")])
        self.assertEqual(p["ready_for_review"],["auto","req","game","low"])
    def test_dependency_blocks(self):
        p=plan([self.task("a"),self.task("b",requires=["a"])])
        self.assertEqual(p["blocked"][0]["missing"],["a"])
    def test_verified_dependency(self):
        self.assertEqual(plan([self.task("a",status="verified"),self.task("b",requires=["a"])])["ready_for_review"],["b"])
    def test_unknown_dependency(self):
        with self.assertRaises(ValueError): plan([self.task("a",requires=["missing"])])
    def test_duplicate(self):
        with self.assertRaises(ValueError): plan([self.task("a"),self.task("a")])
    def test_explicit_block(self):
        self.assertEqual(plan([self.task("a",status="blocked")])["ready_for_review"],[])
if __name__=="__main__": unittest.main()
