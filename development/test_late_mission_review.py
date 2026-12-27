import copy,csv,json,unittest
from pathlib import Path
from validate_late_mission_review import validate_late_review
ROOT=Path(__file__).resolve().parent
def read(n):return json.loads((ROOT/n).read_text())
class LateMissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT/'dialogue_reconciled.csv').open(newline='',encoding='utf-8') as f:dialogue=list(csv.DictReader(f))
        cls.args=(read('requirements.json')['requirements'],read('program_backlog.json')['tasks'],read('mission_acceptance_trace.json'),read('mission_continuity.json'),dialogue,read('ashford_geography.json'),(ROOT/'MASTER_DESIGN_V4_SUPPLEMENT.md').read_text(),read('semantic_review_queue.json'))
    def fixture(self):return copy.deepcopy(self.args)
    def test_current_review(self):self.assertEqual(validate_late_review(*self.args),[])
    def test_unapproved_promotion(self):
        a=self.fixture();next(r for r in a[0] if r['id']=='DS-LATE-M13-01')['status']='ready'
        self.assertTrue(validate_late_review(*a))
    def test_source_drift(self):
        a=self.fixture();next(r for r in a[0] if r['id']=='DS-LATE-M13-01')['source_clause']='invented'
        self.assertTrue(validate_late_review(*a))
    def test_unresolved_dependency(self):
        a=self.fixture();next(r for r in a[1] if r['id']=='ENG-DS-MISSION-M18-06')['requires'].append('ENG-unknown')
        self.assertTrue(validate_late_review(*a))
    def test_m15_heading_only(self):
        a=self.fixture();a[2]['late_mission_batch_11']['heading_only'][0]['status']='implemented'
        self.assertTrue(validate_late_review(*a))
    def test_officer_continuity(self):
        a=self.fixture();next(r for r in a[3]['missions'] if r['id']==17).pop('officerContinuityReview')
        self.assertTrue(validate_late_review(*a))
    def test_wrong_chronology(self):
        a=self.fixture();next(r for r in a[3]['missions'] if r['id']==18)['year']=2046
        self.assertTrue(validate_late_review(*a))
    def test_premature_alliance_gate(self):
        a=self.fixture();next(r for r in a[3]['knowledgeGates']['rules'] if r.get('mission')==16)['knowledge']='HAVEN alliance'
        self.assertTrue(validate_late_review(*a))
    def test_route_drift(self):
        a=self.fixture();next(r for r in a[5]['approvedRouteTopology'] if r['mission']==18)['route'].pop()
        self.assertTrue(validate_late_review(*a))
    def test_dialogue_drift(self):
        a=self.fixture();next(r for r in a[4] if r['index']=='149')['Line']='invented'
        self.assertTrue(validate_late_review(*a))
if __name__=='__main__':unittest.main()
