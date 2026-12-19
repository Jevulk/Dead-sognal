import unittest
from cross_track_controller import select
class ControllerTests(unittest.TestCase):
    def test_limits(self):
        tasks=[{"id":k,"track":k,"status":"open","priority":"P0"} for k in "ABCDE"]
        p=select(tasks,active_tracks=["D"],max_tracks=2)
        self.assertEqual([x["track"] for x in p["selected"]],["B","A"])
        self.assertFalse(p["dispatch_enabled"])
        self.assertFalse(p["limits"]["paid_services_allowed"])
    def test_dependencies(self):
        p=select([{"id":"a","track":"A","status":"open","requires":["b"]},{"id":"b","track":"B","status":"open"}])
        self.assertEqual([x["id"] for x in p["selected"]],["b"])
    def test_creative_gate(self):
        self.assertEqual(select([{"id":"c","track":"C","status":"open"}])["selected"],[])
if __name__=="__main__": unittest.main()
