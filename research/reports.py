"""Evidence-centric reports for non-Finding records; explicit review gate at UI."""
import hashlib,json,html
from .core import now,redact

def report(store,ident,fmt='markdown'):
 rows=[r for r in store.records() if r['id']==int(ident)]
 if not rows:raise ValueError('记录不存在')
 record=rows[0]
 if record['kind'] not in ('analysis','capture','mqtt','finding','workflow'):raise ValueError('该记录不是研究证据')
 data=record['data'];task=store.get(data['task'],'task')
 raw=json.dumps(record,ensure_ascii=False,sort_keys=True)
 document=dict(title='SecUnpack '+record['kind']+' 研究报告草稿',generated=now(),task=task,evidence_id=ident,sha256=hashlib.sha256(raw.encode()).hexdigest(),observed=record,interpretation='未由程序推断；请人工填写',unknowns=['工具输出不等于漏洞成立','外部资产影响未验证'],remediation='根据确认后的根因制定修复和原授权范围内复测',review_required=True)
 def clean(value):
  if isinstance(value,dict):return {k:('[REDACTED]' if k.lower() in ('password','token','secret','api_key','cookie','authorization') else clean(v)) for k,v in value.items()}
  if isinstance(value,list):return [clean(v) for v in value]
  return redact(value) if isinstance(value,str) else value
 safe=json.dumps(clean(document),ensure_ascii=False,indent=2)
 if fmt=='json':return safe
 if fmt=='html':return '<!doctype html><meta charset="utf-8"><title>SecUnpack 报告草稿</title><h1>研究报告草稿</h1><p>人工审核后分享；浏览器打印可另存 PDF。</p><pre>'+html.escape(safe)+'</pre>'
 if fmt!='markdown':raise ValueError('支持 Markdown、JSON、HTML；PDF 请使用浏览器打印')
 return '# SecUnpack 研究报告草稿\n\n    '+safe.replace('\n','\n    ')
