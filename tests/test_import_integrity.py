import base64
import json
import tempfile
import unittest
from pathlib import Path
from research.core import Store
from research.reports import report


class ImportIntegrityTests(unittest.TestCase):
    def test_mixed_batch_and_lossless_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            store = Store(str(Path(folder) / 'db'))
            task = store.task('demo', 'owned', ['http://127.0.0.1:8787/'], [])
            def item(raw, url='http://127.0.0.1:8787/xss'):
                return '<item><url>' + url + '</url><request base64="true">' + base64.b64encode(raw).decode() + '</request></item>'
            first = item(b'\xff')
            text = '<items>' + first + first + item(b'\\xff') + item(b'GET /', 'https://outside.invalid/') + '<item><url>bad</url></item></items>'
            result = store.ingest_burp_summary(task, text)
            self.assertEqual([result[k] for k in ('imported', 'duplicates', 'out_of_scope', 'failed')], [2, 1, 1, 1])
            ident = result['items'][0]['finding']
            evidence = json.loads(store.db.execute('SELECT raw FROM evidence WHERE finding=?', (ident,)).fetchone()[0])
            self.assertEqual(base64.b64decode(evidence['_raw_bytes']['request']), b'\xff')
            self.assertIsNone(evidence['_raw_bytes']['response'])
            self.assertNotIn('_raw_bytes', store.get(ident))
            self.assertFalse(store.get(ident)['response_present'])
            self.assertEqual(json.loads(report(store, ident, 'json'))['evidence_id'], ident)
            store.db.close()

    def test_entities_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            store = Store(str(Path(folder) / 'db'))
            with self.assertRaises(ValueError):
                store.ingest_burp_summary(1, '<!DOCTYPE items><items/>')
            store.db.close()
