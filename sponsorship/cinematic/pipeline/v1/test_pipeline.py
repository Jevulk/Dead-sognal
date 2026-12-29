import copy,json,unittest
from pathlib import Path
from run import validate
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
if __name__=='__main__':unittest.main()
