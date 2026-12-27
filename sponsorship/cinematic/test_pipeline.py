import copy,json,unittest
from pathlib import Path
from pipeline import validate,final_gate
S=json.loads((Path(__file__).parent/'shot-template.json').read_text())
class PolicyTests(unittest.TestCase):
 def test_valid(self):self.assertEqual(validate(S),[])
 def test_no_final_without_approval(self):self.assertFalse(final_gate(S))
 def test_preview_cap(self):s=copy.deepcopy(S);s['preview']['width']=3840;self.assertTrue(validate(s))
 def test_scale(self):s=copy.deepcopy(S);s['scale']['watcher_extended_m']=3;self.assertTrue(validate(s))
 def test_no_spend(self):s=copy.deepcopy(S);s['preview']['budget_usd']=1;self.assertTrue(validate(s))
 def test_privacy(self):s=copy.deepcopy(S);s['release']['audience']='public';self.assertTrue(validate(s))
 def test_not_canon(self):s=copy.deepcopy(S);s['scale']['approved_dimensions']=True;self.assertTrue(validate(s))
 def test_approval_evidence(self):s=copy.deepcopy(S);s['gates']['composition']['status']='approved';self.assertTrue(validate(s));self.assertFalse(final_gate(s))
 def test_all_gates(self):s=copy.deepcopy(S);s['gates']['composition']={'status':'approved','approval_ref':'TEST ONLY','artifact_sha256':'a'*64};s['gates']['motion']={'status':'approved','approval_ref':'TEST ONLY','artifact_sha256':'b'*64};self.assertEqual(validate(s),[]);self.assertTrue(final_gate(s))
if __name__=='__main__':unittest.main()
