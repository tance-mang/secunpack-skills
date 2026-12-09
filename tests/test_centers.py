import sqlite3,tempfile,unittest,subprocess
from pathlib import Path
from unittest.mock import patch
from connectors.registry import Registry
from lab_manager.registry import Manager
class CenterTests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.db=sqlite3.connect(':memory:');self.r=Registry(self.db);self.m=Manager(self.db,self.r)
 def tearDown(self):self.db.close();self.d.cleanup()
 def test_paths_and_persistence(self):
  with self.assertRaises(ValueError):self.r.configure('ida','../fake')
  p=Path(self.d.name)/'ida.exe';p.touch();self.r.configure('ida',str(p));self.assertEqual(Registry(self.db).path('ida'),str(p));self.assertFalse(self.r.detect('ida')['connected'])
 def test_launch_failure_and_timeout(self):
  with patch.object(self.r,'path',return_value='missing.exe'),patch('connectors.registry.subprocess.Popen',side_effect=OSError):
   with self.assertRaises(OSError):self.r.open_application('ida')
  with patch.object(self.r,'path',return_value='tshark'),patch('connectors.registry.subprocess.run',side_effect=subprocess.TimeoutExpired('tshark',5)):
   with self.assertRaises(ValueError):self.r.get_version('tshark')
 def test_lab_crud_and_network(self):
  i=self.m.save({'name':'Web','network':'hostonly'});self.assertEqual(len(self.m.list()),1);self.m.delete(i)
  with self.assertRaises(ValueError):self.m.save({'name':'bad','network':'bridged'})
  with self.assertRaises(ValueError):self.m.vm(999,'start')
 def test_restore_confirmation_mock(self):
  p=Path(self.d.name)/'test.vmx';p.write_text('ethernet0.connectionType = "hostonly"')
  i=self.m.save({'name':'Kali','network':'hostonly','vmx':str(p)})
  with patch.object(self.m,'run',return_value='Total snapshots: 1\nbaseline\n') as run:
   first=self.m.vm(i,'restore','baseline');run.assert_not_called()
   self.assertIn('confirmation',first)
   result=self.m.vm(i,'restore','baseline',first['confirmation']);self.assertEqual(result['action'],'restore')
   self.assertIn('confirmation',self.m.vm(i,'restore','baseline',first['confirmation']))
 def test_analysis_import(self):
  self.assertEqual(self.r.import_data('yakit','{"summary":"offline","source_time":"2026-12-07"}')['summary'],'offline')
  with self.assertRaises(ValueError):self.r.import_data('ida','{}')
 def test_mqtt_rejects_unconfirmed_and_remote(self):
  from connectors.mqtt import execute
  with self.assertRaises(ValueError):execute(self.r,{'host':'127.0.0.1'})
  with self.assertRaises(ValueError):execute(self.r,{'confirmed':True,'host':'remote'})
 def test_version_failure(self):
  with patch.object(self.r,'path',return_value='tshark'),patch('connectors.registry.subprocess.run',return_value=subprocess.CompletedProcess([],1,b'',b'')):
   with self.assertRaises(ValueError):self.r.get_version('tshark')
