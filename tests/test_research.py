import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from research.core import Store, matches, parse, redact
from research.__main__ import server

ROOT = Path(__file__).resolve().parents[1]
class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.path = str(Path(self.tmp.name)/'db.sqlite'); self.s = Store(self.path)
        self.task = self.s.task('test','owned',['http://127.0.0.1:8787/'],['http://127.0.0.1:8787/admin'])
    def tearDown(self):
        self.s.db.close(); self.tmp.cleanup()
    def fixture(self,name): return (ROOT/'examples/research'/name).read_text(encoding='utf-8-sig')
    def test_end_to_end_and_ui(self):
        f = self.s.ingest(self.task,self.fixture('nuclei.jsonl'),'nuclei')[0]
        p = self.s.policy(self.task,self.fixture('policy.json'))
        self.assertEqual(self.s.check(f,p)['status'],'需要复核')
        report = self.s.report(f,p); self.assertIn('suspected',report); self.assertNotIn('demo=secret',report)
        self.assertIn('demo=secret',self.s.db.execute('select raw from evidence').fetchone()[0])
        http = server(self.path,0); thread = threading.Thread(target=http.serve_forever); thread.start()
        try:
            for route in ('/',f'/report/{f}/{p}'):
                with urlopen(f'http://127.0.0.1:{http.server_port}'+route) as r:
                    self.assertEqual(r.status,200); self.assertNotIn(b'demo=secret',r.read())
            with self.assertRaises(HTTPError): urlopen(Request(f'http://127.0.0.1:{http.server_port}/',headers={'Host':'evil.test'}))
        finally: http.shutdown(); thread.join(); http.server_close()
    def test_scope(self):
        for target in ('http://127.0.0.1.evil:8787/','http://127.0.0.1:8788/','https://127.0.0.1:8787/'):
            self.assertFalse(matches(target,['http://127.0.0.1:8787/']))
        for target in ('http://x/a/../b','http://x/%252e%252e/b','http://user@x/'):
            with self.assertRaises(ValueError): matches(target,['http://x/'])
    def test_atomic_rejection(self):
        row=json.loads(self.fixture('nuclei.jsonl')); other=dict(row); other['matched-at']='http://127.0.0.1:8787/admin/x'
        with self.assertRaises(ValueError): self.s.ingest(self.task,json.dumps([row,other]),'nuclei')
        self.assertEqual(len(self.s.records()),1)
    def test_parsers(self):
        self.assertEqual(parse('<items><item><url>http://localhost/</url><request base64="true">R0VUIC8=</request></item></items>','burp-xml')[0]['request'],'GET /')
        for data,fmt in [('{}','nuclei'),('abc','raw'),('<!DOCTYPE x><items/>','burp-xml')]:
            with self.assertRaises(ValueError): parse(data,fmt)
    def test_unknown_policy(self):
        f=self.s.ingest(self.task,self.fixture('nuclei.jsonl'),'nuclei')[0]; p=self.s.policy(self.task,'free form policy')
        self.assertEqual(self.s.check(f,p)['status'],'规则不足')
    def test_redaction(self):
        self.assertNotIn('secret',redact('Authorization: secret\nCookie: secret\npassword=secret&email=a@b.com'))
