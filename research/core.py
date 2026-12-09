"""Offline research records. No target requests or AI calls."""
import base64
import hashlib
import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET


def now():
    return datetime.now(timezone.utc).isoformat()


def redact(value):
    text = str(value)
    text = re.sub(r'(?im)^(authorization|proxy-authorization|cookie|set-cookie):[^\r\n]*', r'\1: [REDACTED]', text)
    text = re.sub(r'(?i)(["\x27]?(?:password|passwd|token|secret|api_key|email|phone|name)["\x27]?\s*[:=]\s*)[^\s&,}\r\n]+', r'\1[REDACTED]', text)
    text = re.sub(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', '[EMAIL]', text)
    text = re.sub(r'(?<!\d)1[3-9]\d{9}(?!\d)', '[PHONE]', text)
    return text


def urlkey(url):
    u = urlsplit(url)
    if u.scheme not in ('http', 'https') or not u.hostname or u.username or u.password:
        raise ValueError('范围必须是无凭据的完整 HTTP(S) URL')
    path = unquote(u.path or '/')
    if '%' in path or '\\' in path or any(p in ('.', '..') for p in path.split('/')):
        raise ValueError('拒绝歧义路径')
    return u.scheme, u.hostname.lower(), u.port or (443 if u.scheme == 'https' else 80), path


def matches(url, scopes):
    a = urlkey(url)
    for scope in scopes:
        b = urlkey(scope)
        prefix = b[3].rstrip('/')
        if a[:3] == b[:3] and (a[3] == prefix or a[3].startswith(prefix + '/')):
            return True
    return False


def parse(data, fmt):
    try:
        if fmt == 'nuclei':
            try:
                rows = json.loads(data)
                rows = rows if isinstance(rows, list) else [rows]
            except json.JSONDecodeError:
                rows = [json.loads(line) for line in data.splitlines() if line.strip()]
            result = []
            for r in rows:
                if not isinstance(r, dict) or 'info' not in r or not ('matched-at' in r or 'host' in r):
                    raise ValueError('不是 Nuclei 记录')
                result.append(dict(type=r['info'].get('name', '未知'), target=r.get('matched-at') or r['host'], source='nuclei', source_time=r.get('timestamp'), request=r.get('request', ''), response=r.get('response', ''), severity=r['info'].get('severity', 'unknown')))
            return result
        if fmt == 'burp-xml':
            if '<!DOCTYPE' in data.upper() or '<!ENTITY' in data.upper():
                raise ValueError('禁止 XML 实体')
            root = ET.fromstring(data)
            if root.tag != 'items':
                raise ValueError('需要 Burp HTTP history items XML')
            def body(item, name):
                e = item.find(name)
                if e is None: return ''
                return base64.b64decode(e.text or '', validate=True).decode('utf-8', 'backslashreplace') if e.get('base64') == 'true' else e.text or ''
            rows = []
            for i in root.findall('item'):
                raw_bytes = {}
                for name in ('request', 'response'):
                    element = i.find(name)
                    content = None if element is None else (base64.b64decode(element.text or '', validate=True) if element.get('base64') == 'true' else (element.text or '').encode('utf-8'))
                    raw_bytes[name] = None if content is None else base64.b64encode(content).decode('ascii')
                    raw_bytes[name + '_sha256'] = None if content is None else hashlib.sha256(content).hexdigest()
                rows.append(dict(type='HTTP 观察记录', target=i.findtext('url'), source='burp', source_time=i.findtext('time'), request=body(i, 'request'), response=body(i, 'response'), response_present=i.find('response') is not None, severity='unknown', _raw_bytes=raw_bytes))
            return rows
        raise ValueError('不支持格式：仅 nuclei JSON/JSONL、burp-xml HTTP history；Burp 项目文件和裸 HTTP 文本不支持')
    except (KeyError, TypeError, AttributeError, ET.ParseError, json.JSONDecodeError) as exc:
        raise ValueError('记录格式无效: ' + str(exc)) from exc


class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute('CREATE TABLE IF NOT EXISTS records (id INTEGER PRIMARY KEY, kind TEXT NOT NULL, data TEXT NOT NULL)')
        self.db.execute('CREATE TABLE IF NOT EXISTS evidence (finding INTEGER PRIMARY KEY, raw TEXT NOT NULL, sha256 TEXT NOT NULL)')
        self.db.commit()

    def add(self, kind, data):
        c = self.db.execute('INSERT INTO records(kind,data) VALUES (?,?)', (kind, json.dumps(data, ensure_ascii=False)))
        return c.lastrowid

    def get(self, ident, kind=None):
        row = self.db.execute('SELECT kind,data FROM records WHERE id=?', (int(ident),)).fetchone()
        if not row or (kind and row[0] != kind): raise ValueError('记录不存在或类型不匹配')
        return json.loads(row[1])

    def records(self):
        return [dict(id=i, kind=k, data=json.loads(d)) for i,k,d in self.db.execute('SELECT id,kind,data FROM records')]

    def task(self, title, authorization, scope, prohibited, status='active', restrictions='禁止破坏性测试'):
        if not title.strip() or not authorization.strip() or not scope: raise ValueError('目标、授权说明和范围不能为空')
        if status not in ('active', 'paused', 'closed'): raise ValueError('无效状态')
        for s in scope + prohibited: urlkey(s)
        with self.db:
            return self.add('task', dict(title=redact(title), authorization=redact(authorization), scope=scope, prohibited=prohibited, status=status, restrictions=redact(restrictions), created=now()))

    def ingest(self, task, data, fmt):
        t = self.get(task, 'task')
        if t['status'] != 'active': raise ValueError('任务未激活')
        rows = parse(data, fmt)
        if not rows: raise ValueError('无可导入记录')
        for r in rows:
            if not matches(r['target'], t['scope']) or matches(r['target'], t['prohibited']): raise ValueError('目标超出任务授权范围：整批拒绝')
        ids = []
        with self.db:
            for r in rows:
                raw = json.dumps(r, ensure_ascii=False)
                digest = hashlib.sha256(raw.encode()).hexdigest()
                existing = self.db.execute('SELECT finding FROM evidence WHERE sha256=?', (digest,)).fetchall()
                duplicate = next((i for (i,) in existing if self.get(i, 'finding')['task'] == int(task)), None)
                if duplicate is not None:
                    ids.append(duplicate)
                    continue
                raw_bytes = r.pop('_raw_bytes', None)
                r = {k: redact(v) if isinstance(v, str) else v for k,v in r.items()}
                if raw_bytes:
                    r['message_hashes'] = {k: v for k, v in raw_bytes.items() if k.endswith('_sha256')}
                r.update(task=int(task), imported=now(), verification='suspected', confidence='unverified-source', cwe=None, cvss=None, unknowns=['扫描器命中不等于漏洞成立', '技术影响及复现条件尚待人工验证'], next_step='在原授权范围内人工核对请求、响应与影响')
                ident = self.add('finding', r)
                self.db.execute('INSERT INTO evidence VALUES (?,?,?)', (ident, raw, hashlib.sha256(raw.encode()).hexdigest()))
                ids.append(ident)
        return ids

    def ingest_burp_summary(self, task, text):
        """UI batch import with per-record outcomes; retain strict ingest API."""
        if len(text.encode('utf-8')) > 2 * 1024 * 1024:
            raise ValueError('XML 超过 2 MiB')
        if '<!DOCTYPE' in text.upper() or '<!ENTITY' in text.upper():
            raise ValueError('禁止 XML 实体')
        try:
            root = ET.fromstring(text)
        except ET.ParseError as exc:
            raise ValueError('Burp XML 格式无效') from exc
        if root.tag != 'items' or not root.findall('item'):
            raise ValueError('需要包含 item 的 Burp HTTP history items XML；不支持项目文件')
        if len(root) > 1000:
            raise ValueError('每批最多 1000 条')
        t = self.get(task, 'task')
        if t['status'] != 'active':
            raise ValueError('任务未激活')
        result = dict(imported=0, duplicates=0, out_of_scope=0, failed=0, items=[])
        for index, item in enumerate(root.findall('item')):
            try:
                single = ET.Element('items'); single.append(item)
                payload = ET.tostring(single, encoding='unicode')
                row = parse(payload, 'burp-xml')[0]
                if not matches(row['target'], t['scope']) or matches(row['target'], t['prohibited']):
                    result['out_of_scope'] += 1
                    result['items'].append(dict(index=index, status='out_of_scope', reason='超出任务授权范围'))
                    continue
                before = self.db.total_changes
                ident = self.ingest(task, payload, 'burp-xml')[0]
                status = 'imported' if self.db.total_changes > before else 'duplicates'
                result[status] += 1
                result['items'].append(dict(index=index, status=status, finding=ident))
            except (ValueError, TypeError, KeyError):
                result['failed'] += 1
                result['items'].append(dict(index=index, status='failed', reason='记录格式或编码无效'))
        return result

    def review(self, finding, status, reviewer, rationale):
        if status not in ('suspected', 'confirmed', 'rejected') or not reviewer.strip() or not rationale.strip():
            raise ValueError('需要有效状态、审核人和证据依据')
        f = self.get(finding, 'finding')
        if status == 'confirmed' and not (f['request'] and f['response']):
            raise ValueError('缺少请求或响应，不能确认为漏洞')
        f['verification'] = {'confirmed':'inconclusive','rejected':'false_positive'}.get(status,status)
        f['confidence'] = 'human-reviewed; not independently verified by software'
        f.setdefault('reviews', []).append(dict(status=status, reviewer=redact(reviewer), rationale=redact(rationale), time=now()))
        with self.db:
            self.db.execute('UPDATE records SET data=? WHERE id=?', (json.dumps(f, ensure_ascii=False), finding))

    def policy(self, task, text):
        self.get(task, 'task')
        try: rules = json.loads(text)
        except json.JSONDecodeError: rules = {'unparsed_text': redact(text)}
        if not isinstance(rules, dict): raise ValueError('规则需为 JSON 对象或文本')
        for key in ('scope','excluded'):
            if key in rules:
                if not isinstance(rules[key], list): raise ValueError('范围需为 URL 数组')
                for s in rules[key]: urlkey(s)
        if rules.get('minimum') not in (None,'info','low','medium','high','critical'): raise ValueError('无效最低严重度')
        for key in ('excluded_types', 'special_restrictions'):
            if key in rules and (not isinstance(rules[key],list) or any(not isinstance(v,str) for v in rules[key])):
                raise ValueError(key + ' 必须为字符串数组')
        for key in ('source','reward_limits'):
            if key in rules and (not isinstance(rules[key],str) or not rules[key].strip()): raise ValueError(key + ' 不能为空')
        if 'source_date' in rules:
            try: datetime.strptime(rules['source_date'], '%Y-%m-%d')
            except (ValueError,TypeError): raise ValueError('来源核对日期必须为 YYYY-MM-DD')
        with self.db: return self.add('policy', dict(task=int(task), rules=rules, imported=now()))

    def check(self, finding, policy):
        f, p = self.get(finding, 'finding'), self.get(policy, 'policy')
        if f['task'] != p['task']: raise ValueError('规则与任务不匹配')
        r = p['rules']; status = '需要复核'; reason = '证据未经人工验证'
        if matches(f['target'], r.get('excluded', [])) or ('scope' in r and not matches(f['target'], r['scope'])):
            status, reason = '范围外', '不符合项目资产范围'
        elif f['type'] in r.get('excluded_types', []):
            status, reason = '不符合已知规则', '漏洞类型被项目明确排除'
        elif r.get('special_restrictions'):
            status, reason = '需要复核', '特殊测试限制需人工检查：' + str(r['special_restrictions'])
        elif not all(k in r for k in ('scope','excluded','minimum','source','source_date','reward_limits')):
            status, reason = '规则不足', '缺少结构化规则或来源日期；不推断未知条款'
        elif r.get('minimum') not in (None, 'info'):
            status, reason = '需要复核', '技术严重度 Unknown，不能用扫描器等级代替门槛判断'
        elif f['verification'] == 'validated': status, reason = '可考虑提交', '内置案例已验证，仍需人工核对政策及实际影响'
        return dict(status=status, reason=reason, severity='unknown', scanner_severity=f['severity'], acceptance='未由平台确认', reward='未知；限制：' + str(r.get('reward_limits', '未知')))

    def report(self, finding, policy):
        f = self.get(finding, 'finding'); t = self.get(f['task'], 'task')
        sections = {'漏洞摘要': f['type'], '资产': f['target'], '授权范围': t, '复现条件': '未知，待人工填写；导入请求不等于已复现', '证据及来源时间': f, '技术影响': '尚未独立验证', '修复建议': '根据确认后的根因制定修复并在原授权范围复测', '验证状态': f['verification'], '平台预检查': self.check(finding, policy), '未知信息': f['unknowns']}
        sections.update({'漏洞类型与 CWE': {'type':f['type'], 'cwe':f['cwe']}, '严重等级及依据':'Unknown；扫描器等级不等于已评估的技术严重度', '复现步骤与验证记录':f.get('validations', []), '实际影响与限制':'仅内置虚构靶场观察；不推断真实资产影响', '需要人工复核的问题':f['unknowns']})
        return '# 漏洞报告草稿（用户审核后自行提交）\n\n' + '\n\n'.join('## '+k+'\n\n    '+redact(json.dumps(v, ensure_ascii=False, indent=2)).replace('\n','\n    ') for k,v in sections.items())
