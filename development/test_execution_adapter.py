import unittest
from execution_adapter import dispatch
class AdapterTests(unittest.TestCase):
    def test_budget_unknown(self):
        self.assertEqual(dispatch([],[],{},1)["reason"],"free_budget_unconfirmed")
    def test_bound(self):
        self.assertEqual(dispatch([],[],{},4,True)["action"],"stop")
    def test_eligible(self):
        self.assertEqual(dispatch([], [{"id":"cache-checkpoint","priority":1,"requires":[],"requirement":"Checkpoint"}],{},1,True)["action"],"gameplay_batch")
    def test_milestone(self):
        self.assertEqual(dispatch([], [{"id":"a"}],{"milestone":{"ready":True}},1,True)["action"],"stop")
    def test_failed(self):
        self.assertEqual(dispatch([{"id":"a","state":"failed"}],[],{},1,True)["action"],"stop")
