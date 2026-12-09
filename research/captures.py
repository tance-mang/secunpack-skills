"""Local capture archive. Raw packets are never included in state or reports."""
import base64
import hashlib
import json
import subprocess
from .core import now

MAGIC = (b'\xd4\xc3\xb2\xa1', b'\xa1\xb2\xc3\xd4', b'\x0a\x0d\x0d\x0a', b'\x4d\x3c\xb2\xa1', b'\xa1\xb2\x3c\x4d')
PROTOCOLS = ('all', 'dns', 'tcp', 'http', 'icmp', 'mqtt')


class Captures:
    def __init__(self, store):
        self.store = store
        store.db.execute('CREATE TABLE IF NOT EXISTS capture_bytes (evidence INTEGER PRIMARY KEY, raw BLOB NOT NULL)')
        store.db.commit()

    def import_data(self, task, encoded, connector, protocol='all'):
        if protocol not in PROTOCOLS:
            raise ValueError('不支持的协议过滤')
        if self.store.get(task, 'task')['status'] != 'active':
            raise ValueError('任务未激活')
        raw = base64.b64decode(encoded, validate=True)
        if len(raw) > 1048576 or len(raw) < 24 or raw[:4] not in MAGIC:
            raise ValueError('需要最大 1 MiB 的 pcap/pcapng 文件')
        digest = hashlib.sha256(raw).hexdigest()
        for record in self.store.records():
            if record['kind'] == 'capture' and record['data'].get('task') == task and record['data'].get('raw_sha256') == digest:
                return {'evidence':record['id'], 'duplicate':True, 'parsed':record['data']}
        data = dict(task=task, source='offline-capture', imported=now(), raw_sha256=digest,
                    size=len(raw), format='pcapng' if raw[:4] == MAGIC[2] else 'pcap',
                    status='unavailable', note='原始文件已保存，尚未解析；文件头识别不等于内容有效')
        with self.store.db:
            ident = self.store.add('capture', data)
            self.store.db.execute('INSERT INTO capture_bytes VALUES (?,?)', (ident, raw))
        return self.parse(ident, connector, protocol)

    def parse(self, ident, connector, protocol='all'):
        if protocol not in PROTOCOLS:
            raise ValueError('不支持的协议过滤')
        data = self.store.get(ident, 'capture')
        row = self.store.db.execute('SELECT raw FROM capture_bytes WHERE evidence=?', (ident,)).fetchone()
        if not row:
            raise ValueError('旧记录没有保存原文件，请重新导入')
        data.pop('data', None)
        data.update(checked_at=now(), protocol=protocol)
        try:
            if not connector.path:
                data.update(status='unavailable', note='未找到 TShark；原始证据已保存，可配置工具后重新解析')
            else:
                data['data'] = connector.import_data(base64.b64encode(row[0]).decode(), protocol)
                data.update(status='parsed', note='离线解析完成，不代表目标已授权或漏洞成立')
        except (ValueError, OSError, subprocess.TimeoutExpired):
            data.update(status='failed', note='解析失败或超时；原始文件保留，可核对格式与工具后重试')
        with self.store.db:
            self.store.db.execute('UPDATE records SET data=? WHERE id=?', (json.dumps(data), ident))
        return {'evidence':ident, 'parsed':data}

    def export(self, ident, confirmed=False):
        if confirmed is not True:
            raise ValueError('原始抓包可能含凭据与个人信息，需要确认下载')
        data = self.store.get(ident, 'capture')
        row = self.store.db.execute('SELECT raw FROM capture_bytes WHERE evidence=?', (ident,)).fetchone()
        if not row:
            raise ValueError('旧记录没有原文件')
        return {'filename':f'capture-{int(ident)}.' + data['format'], 'data':base64.b64encode(row[0]).decode(), 'sha256':data['raw_sha256']}
