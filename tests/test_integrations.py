import unittest,json,threading
from http.server import HTTPServer,BaseHTTPRequestHandler
from research.provider import Provider
from research.connectors import Connector
from research.lab import Lab
class IntegrationTests(unittest.TestCase):
    def test_mock_ai_budget(self):
        class Mock(BaseHTTPRequestHandler):
            def do_POST(self):
                data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                assert 'secret-cookie' not in data['messages'][1]['content']
                self.send_response(200);self.end_headers();self.wfile.write(b'{"choices":[{"message":{"content":"Mock explanation"}}]}')
            def log_message(self,*a):pass
        h=HTTPServer(('127.0.0.1',0),Mock);t=threading.Thread(target=h.serve_forever);t.start()
        try:
            p=Provider();p.configure({'base':f'http://127.0.0.1:{h.server_port}/v1','model':'mock','limit':1})
            p.preview({'request':'Cookie: secret-cookie'});self.assertEqual(p.send()['ai_unverified'],'Mock explanation')
            p.preview({})
            with self.assertRaises(ValueError):p.send()
        finally:h.shutdown();t.join();h.server_close()
    def test_missing_tool(self):
        c=Connector('tshark');c.path=None
        with self.assertRaises(ValueError):c.import_data('AAAA')
        with self.assertRaises(ValueError):c.configure('../bad.exe')
    def test_lab_lifecycle(self):
        lab=Lab()
        try:self.assertTrue(lab.start()['running'])
        finally:self.assertFalse(lab.stop()['running'])
