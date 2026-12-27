import copy,csv,json,unittest
from pathlib import Path
from validate_scene_recovery import validate_scene_recovery
ROOT=Path(__file__).resolve().parent
def read(n):return json.loads((ROOT/n).read_text())
class SceneRecoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT/'dialogue_reconciled.csv').open(newline='',encoding='utf-8') as f:
            dialogue=list(csv.DictReader(f))
        cls.args=(read('requirements.json')['requirements'],read('baseline_priority_audit.json')['requirements'],read('program_backlog.json')['tasks'],read('mission_acceptance_trace.json'),read('mission_continuity.json'),dialogue,read('semantic_review_queue.json'))
    def fixture(self):return copy.deepcopy(self.args)
    def test_current_trace(self):
        self.assertEqual(validate_scene_recovery(*self.args),[])
        self.assertEqual(len(self.args[3]['scene_recovery_batch_10']['requirements']),38)
        self.assertEqual(len(self.args[3]['scene_recovery_batch_10']['heading_only_gaps']),11)
    def test_reject_invented_source(self):
        args=self.fixture();next(x for x in args[0] if x['id']=='DS-SCENE-M03-E01')['source_clause']='invented event'
        self.assertTrue(validate_scene_recovery(*args))
    def test_reject_new_approval(self):
        args=self.fixture();next(x for x in args[0] if x['id']=='DS-SCENE-M03-E01')['status']='ready'
        self.assertTrue(validate_scene_recovery(*args))
    def test_reject_orphan_assignment(self):
        args=self.fixture();args[2].remove(next(x for x in args[2] if x['id']=='ENG-DS-SCENE-M03-E01'))
        self.assertTrue(validate_scene_recovery(*args))
    def test_reject_dialogue_cross_mission(self):
        args=self.fixture();next(x for x in args[5] if x['index']=='25')['Mission']='4'
        self.assertTrue(validate_scene_recovery(*args))
    def test_reject_heading_promoted(self):
        args=self.fixture();args[3]['scene_recovery_batch_10']['heading_only_gaps'][0]['status']='implemented'
        self.assertTrue(validate_scene_recovery(*args))
    def test_reject_invented_home_return(self):
        args=self.fixture();next(x for x in args[4]['missions'] if x['id']==11)['homeReturnAfter']=True
        self.assertTrue(validate_scene_recovery(*args))
    def test_preserve_hud_and_draft_lines(self):
        key='DS-SCENE-M10-E02';r=next(x for x in self.args[0] if x['id']==key)
        self.assertIsNone(r['engineering_review']['objective_text'])
        self.assertEqual(r['engineering_review']['dialogue_rows'],[126,127,128,129])
        self.assertEqual({x['Approval'] for x in self.args[5] if int(x['index']) in [126,127,128,129]},{'Draft'})
if __name__=='__main__':unittest.main()
