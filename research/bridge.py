"""Authenticated one-way HTTP evidence bridge; credentials live only in memory."""
import base64
import hashlib
import json
import secrets
import time
import xml.etree.ElementTree as ET

class Bridge:
    def __init__(self):
        self.token=None;self.last_seen=None;self.audit=[]
    def pair(self):
        self.token=secrets.token_urlsafe(32);self.last_seen=None
        return {'token':self.token,'status':'paired; awaiting communication'}
    def disconnect(self):
        self.token=None;self.last_seen=None
    def authenticate(self, headers):
        return bool(self.token and not headers.get('Origin') and not headers.get('Sec-Fetch-Site') and secrets.compare_digest(headers.get('Authorization',''),'Bearer '+self.token))
    def receive(self,store,data):
        rows=data.get('records');task=int(data['task'])
        if not isinstance(rows,list) or not 1 <= len(rows) <= 100:raise ValueError('批量数量必须为 1–100')
        result={'imported':0,'duplicates':0,'failed':0,'items':[]}
        for row in rows:
            try:
                if not isinstance(row,dict) or not isinstance(row.get('url'),str):raise ValueError('记录格式无效')
                root=ET.Element('items');item=ET.SubElement(root,'item')
                ET.SubElement(item,'url').text=row['url'];ET.SubElement(item,'time').text=row.get('time')
                raw={}
                for key in ('request','response'):
                    value=row.get(key)
                    if value is None and key=='response':raw[key]=None;continue
                    if not isinstance(value,str):raise ValueError('HTTP 消息必须为 Base64')
                    content=base64.b64decode(value,validate=True)
                    if len(content)>512*1024:raise ValueError('单条消息过大')
                    raw[key]=value
                    raw[key+'_sha256']=hashlib.sha256(content).hexdigest()
                    ET.SubElement(item,key,base64='true').text=value
                # Reuse the existing parser, scope check and Finding storage.
                before=store.db.execute("SELECT COUNT(*) FROM records WHERE kind='finding'").fetchone()[0]
                ident=store.ingest(task,ET.tostring(root,encoding='unicode'),'burp-xml')[0]
                store.db.execute('CREATE TABLE IF NOT EXISTS bridge_bytes (finding INTEGER PRIMARY KEY, data TEXT NOT NULL)')
                with store.db:store.db.execute('INSERT OR IGNORE INTO bridge_bytes VALUES (?,?)',(ident,json.dumps(raw)))
                after=store.db.execute("SELECT COUNT(*) FROM records WHERE kind='finding'").fetchone()[0]
                result['imported' if after>before else 'duplicates']+=1
                result['items'].append({'finding':ident,'status':'accepted'})
            except (ValueError,TypeError,KeyError):
                result['failed']+=1;result['items'].append({'status':'rejected','reason':'格式无效、任务不可用或目标超出授权范围'})
        self.last_seen=time.time();self.audit.append({k:result[k] for k in ('imported','duplicates','failed')});self.audit=self.audit[-100:]
        return result
    def status(self):
        return dict(paired=bool(self.token),connected=bool(self.last_seen and time.time()-self.last_seen<60),audit=self.audit)
