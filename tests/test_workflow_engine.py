import unittest,tempfile,json
from pathlib import Path
from research.core import Store
from research.workflow import Workflow
from research.reports import report
class WorkflowEngineTests(unittest.TestCase):
 def test_resume_and_report(self):
  with tempfile.TemporaryDirectory() as d:
   s=Store(str(Path(d)/'db'));t=s.task('demo','owned',['http://127.0.0.1:8787/'],[])
   f=s.ingest(t,json.dumps({'info':{'name':'demo'},'matched-at':'http://127.0.0.1:8787/xss'}),'nuclei')[0];p=s.policy(t,'unknown');w=Workflow(s);i=w.create(t,f,p,'xss')
   self.assertEqual(w.advance(i)['steps'][0]['status'],'needs_confirmation')
   w.control(i,'stop')
   with self.assertRaises(ValueError):w.advance(i,True)
   w.control(i,'resume')
   for _ in range(4):result=w.advance(i,True)
   self.assertEqual(result['status'],'done');self.assertIn('evidence_id',report(s,f,'json'));self.assertIn('<pre>',report(s,f,'html'));s.db.close()
 def test_service_guards(self):
  from lab_manager.services import check_web,Broker
  with self.assertRaises(ValueError):check_web('http://outside.invalid/')
  with self.assertRaises(ValueError):Broker().start(None)
 def test_reverse_rejects_bad_sample(self):
  from connectors.reverse import analyze
  with self.assertRaises(ValueError):analyze(None,'bm90IGEgc2FtcGxl')
