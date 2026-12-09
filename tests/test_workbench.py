import json,tempfile,threading,unittest
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError
from research.workbench import server

class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.http=server(str(Path(self.tmp.name)/'db'),0)
        self.thread=threading.Thread(target=self.http.serve_forever);self.thread.start();self.base=f'http://127.0.0.1:{self.http.server_port}'
        self.token=json.load(urlopen(self.base+'/api/state'))['token']
    def tearDown(self):
        self.http.shutdown();self.thread.join();self.http.server_close();self.tmp.cleanup()
    def post(self,name,data,token=None):
        return json.load(urlopen(Request(self.base+'/api/'+name,data=json.dumps(data).encode(),headers={'Content-Type':'application/json','Origin':self.base,'X-CSRF-Token':self.token if token is None else token})))['result']
    def test_complete_without_ai(self):
        self.assertEqual(self.post('environment',{})['listener'],'127.0.0.1')
        self.assertIn(b'setupSteps',urlopen(self.base+'/setup.js').read())
        d=self.post('demo',{});f=d['findings'][0]
        self.assertEqual(self.post('verify',{'finding':f,'case':'xss'})['status'],'validated')
        self.assertEqual(self.post('retest',{'finding':f,'case':'xss'})['status'],'false_positive')
        self.assertIn('草稿',self.post('report',{'finding':f,'policy':d['policy']}))
        self.assertEqual(self.post('edit',{'task':d['task'],'title':'paused','status':'paused'})['status'],'paused')
        self.assertEqual(self.post('verify',{'finding':f,'case':'xss'})['status'],'blocked')
    def test_security(self):
        for path in ('/../research-local.sqlite','/api/unknown'):
            with self.assertRaises(HTTPError):urlopen(self.base+path)
        with self.assertRaises(HTTPError) as e:self.post('demo',{},'invalid')
        self.assertEqual(e.exception.code,403)
        import http.client
        c=http.client.HTTPConnection('127.0.0.1',self.http.server_port)
        c.request('POST','/api/import',headers={'Origin':self.base,'X-CSRF-Token':self.token,'Content-Length':str(3*1024*1024),'Content-Type':'application/json'})
        self.assertEqual(c.getresponse().status,413);c.close()
        with self.assertRaises(HTTPError):self.post('import',{'task':1,'text':'broken','format':'nuclei'})
    def test_tools_do_not_claim_connection(self):
        self.assertTrue(all(not r['connected'] for r in self.post('tools',{})))
