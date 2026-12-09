import base64
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from research.core import Store
from research.captures import Captures


class CaptureArchiveTests(unittest.TestCase):
    def test_offline_storage_retry_dedup_and_export(self):
        raw = (Path(__file__).resolve().parents[1] / 'examples/research/fictional-dns.pcap').read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            store = Store(str(Path(directory) / 'db'))
            task = store.task('test', 'owned capture', ['http://127.0.0.1/'], [])
            archive = Captures(store)
            connector = Mock(path=None)
            encoded = base64.b64encode(raw).decode()
            result = archive.import_data(task, encoded, connector)
            ident = result['evidence']
            self.assertEqual(result['parsed']['status'], 'unavailable')
            connector.import_data.assert_not_called()
            self.assertTrue(archive.import_data(task, encoded, connector)['duplicate'])
            self.assertNotIn(encoded, json.dumps(store.records()))
            with self.assertRaises(ValueError): archive.export(ident)
            self.assertEqual(base64.b64decode(archive.export(ident, True)['data']), raw)
            connector.path = 'mock-tshark'
            connector.import_data.return_value = {'rows':[['DNS']]}
            self.assertEqual(archive.parse(ident, connector, 'dns')['parsed']['status'], 'parsed')
            connector.import_data.side_effect = ValueError('malformed')
            self.assertEqual(archive.parse(ident, connector)['parsed']['status'], 'failed')
            self.assertEqual(base64.b64decode(archive.export(ident, True)['data']), raw)
            store.db.close()

    def test_invalid_input_does_not_create_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            store = Store(str(Path(directory) / 'db'))
            task = store.task('test', 'owned', ['http://127.0.0.1/'], [])
            archive = Captures(store)
            for encoded in ('invalid!', base64.b64encode(b'bad').decode(), base64.b64encode(b'x'*1048577).decode()):
                with self.assertRaises(ValueError): archive.import_data(task, encoded, Mock(path=None))
            self.assertEqual(len(store.records()), 1)
            with self.assertRaises(ValueError): archive.parse(task, Mock(), 'tcp || http')
            store.db.close()
