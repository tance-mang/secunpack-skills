"""Deterministic in-process execution of the bundled lab; no network client."""
import importlib.util
import hashlib
from pathlib import Path
from urllib.parse import urlencode
from .core import now, matches

LAB = Path(__file__).resolve().parents[1] / 'learning-paths/web-security/labs/01-local-web-security/app/server.py'
STATUSES = {'suspected', 'validated', 'inconclusive', 'false_positive', 'blocked'}


def run_case(case, fixed=False):
    if case not in ('sqli', 'xss'): raise ValueError('仅支持内置 sqli / xss 案例')
    spec = importlib.util.spec_from_file_location('secunpack_bundled_lab', LAB)
    lab = importlib.util.module_from_spec(spec); spec.loader.exec_module(lab)
    captured = []
    class Capture(lab.Handler):
        def __init__(self): pass
        def send_html(self, content, status=200, headers=None): captured.append((status, content))
    term = "x' OR '1'='1" if case == 'sqli' else '<b>secunpack-marker</b>'
    def request(value):
        h = Capture(); h.path = '/' + case + '?' + urlencode({'q': value}); h.do_GET()
        return captured[-1][1]
    try:
        output = request(term); normal = request('notebook' if case == 'sqli' else 'plain-marker')
    finally: lab.DB.close()
    import re
    if case == 'sqli':
        chunks = re.findall(r'<section class="(unsafe|safe)">(.*?)</section>', output, re.S)
        parts = dict(chunks)
        vulnerable = 'keyboard' in parts.get('unsafe', '')
        corrected = '没有匹配记录' in parts.get('safe', '')
        functional = 'notebook — stationery' in normal
    else:
        parts = dict(re.findall(r"<div class='(unsafe|safe)'>(.*?)</div>", output, re.S))
        vulnerable = '<b>secunpack-marker</b>' in parts.get('unsafe', '')
        corrected = '&lt;b&gt;secunpack-marker&lt;/b&gt;' in parts.get('safe', '')
        functional = 'plain-marker' in normal
    status = ('false_positive' if fixed else 'validated') if vulnerable and corrected and functional else 'inconclusive'
    return dict(status=status, case=case, fixed=fixed, source=str(LAB.relative_to(LAB.parents[5])), time=now(), input=term, output=output, normal_output=normal, functional=functional, correction_observed=corrected, limitation='仅验证内置对照实现；XSS 案例验证 HTML 编码条件，未执行浏览器 JavaScript')


def verify(store, finding, case, fixed=False):
    f = store.get(finding, 'finding'); task = store.get(f['task'], 'task')
    expected = 'http://127.0.0.1:8787/' + case
    if case not in ('sqli','xss'): raise ValueError('未知内置案例')
    if fixed and not any(v.get('case') == case and v.get('status') == 'validated' and not v.get('fixed') for v in f.get('validations',[])):
        result = dict(status='blocked', reason='复测前必须保留同案例的成功原始验证', time=now())
    elif task['status'] != 'active' or not task['authorization'] or f['target'] != expected or not matches(expected,task['scope']) or matches(expected,task['prohibited']):
        result = dict(status='blocked', reason='仅允许任务授权的内置本机案例，拒绝其他目标', time=now())
    else:
        try: result = run_case(case, fixed)
        except (OSError, RuntimeError, ValueError) as exc:
            result = dict(status='inconclusive', reason=str(exc), time=now())
    result['evidence_id'] = f'V{finding}-' + str(len(f.get('validations',[]))+1)
    result['source_sha256'] = hashlib.sha256(LAB.read_bytes()).hexdigest()
    f.setdefault('validations', []).append(result)
    f['verification'] = result['status']
    f['confidence'] = 'deterministic-bundled-lab' if result['status'] in ('validated','false_positive') else 'insufficient'
    if result['status'] == 'validated': f['cwe'] = 'CWE-89' if case == 'sqli' else 'CWE-79'
    import json
    with store.db: store.db.execute('UPDATE records SET data=? WHERE id=?',(json.dumps(f,ensure_ascii=False),finding))
    return result


def export(store, finding):
    f = store.get(finding, 'finding')
    result = dict(finding_id=finding, target=f['target'], source_tool=f['source'], vulnerability_type=f['type'], cwe=f['cwe'], severity='unknown', scanner_severity=f['severity'], evidence=[dict(evidence_id=f'E{finding}',request=f['request'],response=f['response'],source_time=f['source_time'])], confidence=f['confidence'], validation_status={'confirmed':'inconclusive','rejected':'false_positive'}.get(f['verification'],f['verification']), scope_status='in_scope', policy_check=None, report_status='draft', timestamps={'imported':f['imported']}, notes=f['unknowns'], validations=f.get('validations',[]))
    validate(result)
    return result


def validate(f):
    required = {'finding_id':int,'target':str,'source_tool':str,'vulnerability_type':str,'severity':str,'evidence':list,'confidence':str,'validation_status':str,'scope_status':str,'report_status':str,'timestamps':dict,'notes':list}
    if any(k not in f or not isinstance(f[k],t) for k,t in required.items()) or 'cwe' not in f or 'policy_check' not in f or f['validation_status'] not in STATUSES:
        raise ValueError('Finding Schema 无效')
    from .core import urlkey
    urlkey(f['target'])
    if type(f['finding_id']) is not int or f['finding_id'] < 1: raise ValueError('finding_id 无效')
    if f['cwe'] is not None and (not isinstance(f['cwe'],str) or not __import__('re').fullmatch(r'CWE-\d+',f['cwe'])): raise ValueError('CWE 无效')
    if f['severity'] not in ('unknown','info','low','medium','high','critical'): raise ValueError('severity 无效')
    if not f['evidence'] or any(not isinstance(e,dict) or any(k not in e for k in ('evidence_id','request','response','source_time')) or not all(isinstance(e[k],str) for k in ('evidence_id','request','response')) for e in f['evidence']): raise ValueError('evidence 无效')
    if any(not isinstance(n,str) for n in f['notes']): raise ValueError('notes 无效')
    if f['policy_check'] is not None and not isinstance(f['policy_check'],dict): raise ValueError('policy_check 无效')
    from datetime import datetime
    try: datetime.fromisoformat(f['timestamps']['imported'])
    except (ValueError,TypeError,KeyError): raise ValueError('timestamps 无效')
    return True
