import unittest
from execution_guard import validate_queue
from continuation import decide
from orchestrator import plan

A = {"id":"cache-checkpoint","priority":1,"requires":["cache-reward","cache-feedback"],"requirement":"Checkpoint"}
B = {"id":"cache-discovery","priority":2,"requires":["cache-checkpoint"],"requirement":"Discovery"}
DONE = [{"id":i,"state":"passed"} for i in ("cache-reward","cache-feedback")]
class ExecutionGuardTests(unittest.TestCase):
    def test_approved_ready(self):
        self.assertEqual(validate_queue(DONE+[dict(A,state="pending")],[A,B]),[])
        self.assertEqual(decide(DONE,[A,B],{},1),"continue")
        self.assertEqual(plan(DONE,[A,B],{})[0],[A])
    def test_reject_unapproved(self):
        self.assertTrue(validate_queue(DONE+[dict(B,state="pending")],[A]))
    def test_reject_unsupported(self):
        self.assertTrue(validate_queue(DONE,[dict(A,id="new-unimplemented")]))
    def test_reject_modified_metadata(self):
        self.assertTrue(validate_queue(DONE+[dict(A,state="pending",requirement="other")],[A]))
    def test_reject_dependency_pending(self):
        self.assertTrue(validate_queue(DONE+[dict(A,state="pending"),dict(B,state="pending")],[A,B]))
    def test_reject_duplicates(self):
        self.assertTrue(validate_queue(DONE+DONE,[A]))
        self.assertTrue(validate_queue(DONE,[A,A]))
    def test_reject_failed_and_blocked(self):
        self.assertEqual(decide(DONE+[dict(A,state="failed")],[A],{},1),"blocked")
        self.assertEqual(plan(DONE,[A],{"candidate":{"verification":"failed"}})[1],"blocked")
        self.assertEqual(plan(DONE,[A],{"execution":{"state":"blocked"}})[1],"blocked")
    def test_historical_not_admissible(self):
        self.assertTrue(validate_queue([{"id":"cache-reward","state":"pending"}],[A]))
    def test_reject_fabricated_passed(self):
        self.assertTrue(validate_queue(DONE+[{"id":"shelter-map","state":"passed"}],[A]))
    def test_reject_cycle(self):
        self.assertTrue(validate_queue(DONE,[dict(A,requires=[B["id"]]),B]))
    def test_budget_milestone(self):
        self.assertEqual(decide(DONE,[A],{},0),"budget_exhausted")
        self.assertEqual(decide(DONE,[A],{"milestone":{"ready":True}},1),"milestone_pause")
    def test_exhausted(self):
        q=DONE+[dict(A,state="passed"),dict(B,state="passed")]
        self.assertEqual(decide(q,[A,B],{},1),"roadmap_exhausted")
        self.assertEqual(plan(q,[A,B],{})[0],[])
