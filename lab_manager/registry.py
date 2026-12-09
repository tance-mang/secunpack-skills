import json,re,secrets,time,subprocess
from pathlib import Path
class Manager:
 def __init__(self,db,tools):
  self.db=db;self.tools=tools
  db.execute('CREATE TABLE IF NOT EXISTS labs(id INTEGER PRIMARY KEY,data TEXT NOT NULL)')
  db.execute('CREATE TABLE IF NOT EXISTS confirmations(token TEXT PRIMARY KEY,payload TEXT,expires REAL)');db.commit()
 def save(self,data,ident=None):
  if not isinstance(data,dict) or not str(data.get('name','')).strip():raise ValueError('名称必填')
  if data.get('network') not in ('hostonly','lan-segment'):raise ValueError('仅登记 Host-only 或 LAN Segment 靶场')
  if data.get('vmx'):
   p=Path(data['vmx'])
   if not p.is_absolute() or p.suffix.lower()!='.vmx' or not p.is_file() or p.stat().st_size>1024*1024:raise ValueError('VMX 路径无效')
   text=p.read_text(encoding='utf-8',errors='replace')
   modes=re.findall(r'ethernet\d+\.connectionType\s*=\s*"([^"]+)"',text,re.I)
   if any(m.lower() not in ('hostonly','pvn') for m in modes) or not modes:raise ValueError('VMX 未确认隔离网络，请先在 VMware 配置 Host-only/LAN Segment')
   data['observed_network']=modes
  with self.db:
   if ident is None:ident=self.db.execute('INSERT INTO labs(data) VALUES (?)',(json.dumps(data,ensure_ascii=False),)).lastrowid
   else:
    self.get(ident);self.db.execute('UPDATE labs SET data=? WHERE id=?',(json.dumps(data,ensure_ascii=False),ident))
  return ident
 def get(self,ident):
  row=self.db.execute('SELECT data FROM labs WHERE id=?',(int(ident),)).fetchone()
  if not row:raise ValueError('靶场不存在')
  return json.loads(row[0])
 def list(self):return [dict(id=i,**json.loads(d)) for i,d in self.db.execute('SELECT id,data FROM labs')]
 def delete(self,ident):
  self.get(ident)
  with self.db:self.db.execute('DELETE FROM labs WHERE id=?',(int(ident),))
  return {'removed':'仅移除配置；未删除虚拟机'}
 def run(self,args):
  path=self.tools.path('vmrun')
  if not path:raise ValueError('未配置 vmrun')
  try:r=subprocess.run([path,*args],capture_output=True,timeout=30)
  except subprocess.TimeoutExpired:raise ValueError('vmrun 超时') from None
  if r.returncode:raise ValueError('vmrun 执行失败，请在 VMware 检查状态')
  return r.stdout.decode('utf-8','replace')
 def vm(self,ident,action,snapshot='',confirmation=None):
  lab=self.get(ident);vmx=lab.get('vmx')
  if not vmx or not Path(vmx).is_file():raise ValueError('VM 不存在')
  if action=='start': self.save(lab,int(ident))  # Recheck current isolation before every start.
  if action not in ('status','start','stop','suspend','snapshots','snapshot','restore'):raise ValueError('操作不可用')
  if action in ('snapshot','restore') and (not snapshot or len(snapshot)>100 or any(c in snapshot for c in '\r\n\0')):raise ValueError('快照名称无效')
  payload=json.dumps([int(ident),action,snapshot])
  if action in ('restore','stop'):
   row=self.db.execute('SELECT payload,expires FROM confirmations WHERE token=?',(confirmation or '',)).fetchone()
   if not row or row[0]!=payload or row[1]<time.time():
    token=secrets.token_urlsafe(24)
    with self.db:self.db.execute('INSERT INTO confirmations VALUES (?,?,?)',(token,payload,time.time()+60))
    return {'confirmation':token,'warning':'此操作可能丢弃未保存状态；恢复快照将丢弃快照后的状态变化。确认后再次执行。'}
   with self.db:self.db.execute('DELETE FROM confirmations WHERE token=?',(confirmation,))
  if action=='status':return {'running':vmx in self.run(['list']).splitlines()}
  if action=='restore' and snapshot not in self.run(['listSnapshots',vmx]).splitlines()[1:]:raise ValueError('快照不存在')
  args={'start':['start',vmx,'gui'],'stop':['stop',vmx,'soft'],'suspend':['suspend',vmx,'soft'],'snapshots':['listSnapshots',vmx],'snapshot':['snapshot',vmx,snapshot],'restore':['revertToSnapshot',vmx,snapshot]}[action]
  return {'output':self.run(args),'action':action}
