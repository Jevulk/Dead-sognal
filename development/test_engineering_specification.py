"""Trace and dependency checks for batch 09; not a gameplay acceptance suite."""
import json
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parent
def read(name):return json.loads((ROOT/name).read_text())
class EngineeringSpecificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows={x['id']:x for x in read('requirements.json')['requirements']}
        cls.jobs={x['id']:x for x in read('program_backlog.json')['tasks']}
        cls.review={x['id']:x for x in read('semantic_review_queue.json')['items']}
        cls.trace=read('mission_acceptance_trace.json')
        cls.ids=cls.trace['engineering_review']['requirement_ids']
    def test_exact_batch_scope(self):
        expected={f'DS-CANON-DELTA-{i:02}' for i in range(8,20)}|{f'DS-PLAY-{i:02}' for i in range(1,8)}|{'DS-ATLAS-03'}
        self.assertEqual(set(self.ids),expected);self.assertEqual(len(self.ids),20)
    def test_spec_trace_and_unverified_state(self):
        for key in self.ids:
            with self.subTest(key=key):
                row=self.rows[key]; spec=row['engineering_review'];job=self.jobs['ENG-'+key]
                for f in ('given','when','then','negative_control','remaining','source_reference'):self.assertTrue(spec[f])
                self.assertEqual(row['acceptance'],row['test']['expected'])
                self.assertEqual(row['acceptance'],job['acceptance'])
                self.assertEqual(row['assignment']['action'],job['action'])
                self.assertEqual(row['assignment']['dependencies'],job['requires'])
                self.assertEqual(row['test']['id'],job['test_id'])
                self.assertEqual((row['status'],job['status'],row['assignment']['state'],row['test']['state']),('blocked','blocked','draft','draft'))
                self.assertFalse(row['evidence'])
                self.assertEqual(self.review[key]['engineeringDisposition'],'specified_blocked')
    def test_dependencies_exist_and_acyclic(self):
        def walk(key,seen):
            self.assertNotIn(key,seen)
            for dep in self.jobs[key]['requires']:
                self.assertIn(dep,self.jobs)
                walk(dep,seen|{key})
        for key in self.ids:walk('ENG-'+key,set())
    def test_m01_source_and_m10_non_equivalence(self):
        m01=self.trace['missions'][0]
        self.assertTrue({f'DS-CANON-DELTA-{i:02}' for i in range(8,20)}<=set(m01['requirement_ids']))
        m10=self.trace['missions'][9]
        self.assertNotIn('DS-CANON-DELTA-15',m10['requirement_ids'])
        self.assertIn('DS-CANON-DELTA-15',m10['continuity_dependencies'])
if __name__=='__main__':unittest.main()
