import json
from unittest.mock import patch
import unittest
import test_research
from research.validation import verify, export, validate, run_case

class WorkflowTests(unittest.TestCase):
    setUp = test_research.ResearchTests.setUp
    tearDown = test_research.ResearchTests.tearDown
    fixture = test_research.ResearchTests.fixture
    def finding(self,case):
        data=json.loads(self.fixture('nuclei.jsonl'));data['matched-at']='http://127.0.0.1:8787/'+case;data['info']['name']=case
        return self.s.ingest(self.task,json.dumps(data),'nuclei')[0]
    def test_sqli_report(self):
        f=self.finding('sqli');self.assertEqual(verify(self.s,f,'sqli')['status'],'validated')
        p=self.s.policy(self.task,self.fixture('policy.json'))
        self.assertIn('validated',self.s.report(f,p));self.assertTrue(validate(export(self.s,f)))
    def test_fixed_xss(self):
        f=self.finding('xss');self.assertEqual(verify(self.s,f,'xss')['status'],'validated')
        r=verify(self.s,f,'xss',True);self.assertEqual(r['status'],'false_positive');self.assertTrue(r['functional'])
        self.assertEqual(len(export(self.s,f)['validations']),2)
    def test_exclusion(self):
        f=self.finding('sqli');verify(self.s,f,'sqli')
        p=json.loads(self.fixture('policy.json'));p['excluded_types']=['sqli']
        self.assertEqual(self.s.check(f,self.s.policy(self.task,json.dumps(p)))['status'],'不符合已知规则')
    def test_duplicates(self):
        self.assertEqual(self.finding('sqli'),self.finding('sqli'))
    def test_failure_and_schema(self):
        f=self.finding('xss');self.assertEqual(verify(self.s,f,'sqli')['status'],'blocked')
        with patch('research.validation.run_case',return_value={'status':'inconclusive'}):
            self.assertEqual(verify(self.s,f,'xss')['status'],'inconclusive')
        with self.assertRaises(ValueError):validate({})
        with self.assertRaises(ValueError):run_case('external')

    def test_retest_requires_baseline(self):
        f=self.finding('xss')
        self.assertEqual(verify(self.s,f,'xss',True)['status'],'blocked')
    def test_policy_validation_and_unknown_severity(self):
        f=self.finding('sqli');verify(self.s,f,'sqli')
        rules=json.loads(self.fixture('policy.json'))
        self.assertEqual(self.s.check(f,self.s.policy(self.task,json.dumps(rules)))['status'],'需要复核')
        for field,value in [('excluded_types','sqli'),('source_date','yesterday'),('special_restrictions',True)]:
            invalid=dict(rules);invalid[field]=value
            with self.assertRaises(ValueError):self.s.policy(self.task,json.dumps(invalid))
    def test_nested_schema(self):
        f=export(self.s,self.finding('sqli'))
        f['evidence']=[{}]
        with self.assertRaises(ValueError):validate(f)
