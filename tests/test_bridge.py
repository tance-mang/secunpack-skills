import base64,json,unittest
import test_workbench
from urllib.request import Request,urlopen
from urllib.error import HTTPError
class BridgeTests(unittest.TestCase):
    setUp=test_workbench.WorkbenchTests.setUp
    tearDown=test_workbench.WorkbenchTests.tearDown
    post=test_workbench.WorkbenchTests.post
    def test_bridge_protocol(self):
        d=self.post('demo',{});token=self.post('pair',{})['token']
        data={'task':d['task'],'records':[{'url':'http://127.0.0.1:8787/xss','request':base64.b64encode(b'GET / HTTP/1.1\r\n\r\n\xff\x00').decode(),'response':None}]}
        def send(key,origin=None):
            headers={'Content-Type':'application/json','Authorization':'Bearer '+key}
            if origin:headers['Origin']=origin
            return json.load(urlopen(Request(self.base+'/bridge/records',data=json.dumps(data).encode(),headers=headers)))['result']
        for key,origin in [('',None),('bad',None),(token,self.base)]:
            with self.assertRaises(HTTPError):send(key,origin)
        self.assertEqual(send(token)['imported'],1);self.assertEqual(send(token)['duplicates'],1)
        data['records'][0]['url']='https://outside.invalid/'
        self.assertEqual(send(token)['failed'],1)
        self.post('unpair',{})
        with self.assertRaises(HTTPError):send(token)
