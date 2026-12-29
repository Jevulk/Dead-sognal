import copy,json,unittest,tempfile
from unittest.mock import patch
from pathlib import Path
from run import validate,plan
ROOT=Path(__file__).resolve().parent
class Pipeline(unittest.TestCase):
 def setUp(self):
  self.reg=json.loads((ROOT/'asset-registry.json').read_text());self.recipe=json.loads((ROOT/'scene-recipe.json').read_text())
 def test_current(self):self.assertTrue(validate(self.reg,self.recipe))
 def bad(self,edit):
  x=copy.deepcopy(self.recipe);edit(x)
  with self.assertRaises(ValueError):validate(self.reg,x)
 def test_production_blocked(self):self.bad(lambda x:x.update(mode='production'))
 def test_unknown_clip(self):self.bad(lambda x:x['shots'][0].update(clip='missing'))
 def test_duplicate_shot(self):self.bad(lambda x:x['shots'][1].update(id=x['shots'][0]['id']))
 def test_bad_dimensions(self):self.bad(lambda x:x.update(width=641))
 def test_unimplemented_transition(self):self.bad(lambda x:x.update(transition='dissolve'))
 def test_blocked_action(self):
  self.reg['clips']['left_palm_grip']['bindings']['V27_Left_Hand_Rig']='BODY_Pickup_Exit_v20'
  with self.assertRaises(ValueError):validate(self.reg,self.recipe)
 def preflight(self,budget,hit=False):
  with tempfile.TemporaryDirectory() as td, patch('run.cache_valid',return_value=hit):
   return plan(self.reg,self.recipe,Path(td),'source','renderer','version',budget)
 def test_cold_budget(self):
  x=self.preflight(85);self.assertEqual(x['new_frames_required'],86);self.assertFalse(x['within_budget'])
 def test_warm_zero_budget(self):
  x=self.preflight(0,True);self.assertEqual(x['new_frames_required'],0);self.assertTrue(x['within_budget'])
 def test_repeat_counted_once(self):
  self.recipe['shots'].append({'id':'second-grip','clip':'left_palm_grip'})
  x=self.preflight(86);self.assertEqual(x['new_frames_required'],86);self.assertEqual(x['output_frames'],116);self.assertEqual(x['shots'][-1]['state'],'repeat')
 def test_negative_budget_rejected(self):
  with self.assertRaises(ValueError):self.preflight(-1)
if __name__=='__main__':unittest.main()
