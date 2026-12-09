import json,os,shutil,subprocess
from pathlib import Path
from research.core import redact
TOOLS={
 'ghidra-headless':(['analyzeHeadless.bat','analyzeHeadless'],None,['offline-analysis']),
 'mqttx-cli':(['mqttx.exe','mqttx'],['--version'],['local-mqtt-confirmed']),
 'burp':(['burpsuite.exe','BurpSuiteCommunity.exe','BurpSuitePro.exe'],None,['gui','burp-xml','paired-bridge']),
 'wireshark':(['Wireshark.exe','wireshark'],['--version'],['gui']),
 'tshark':(['tshark.exe','tshark'],['--version'],['offline-pcap']),
 'nuclei':(['nuclei.exe','nuclei'],['-version'],['nuclei-json']),
 'yakit':(['Yakit.exe','yakit'],None,['gui','analysis-json']),
 'yak':(['yak.exe','yak'],['version'],['version']),
 'ida':(['ida.exe','ida64.exe','ida'],None,['gui','analysis-json']),
 'ghidra':(['ghidraRun.bat','ghidraRun'],None,['gui','analysis-json']),
 'mqttx':(['MQTTX.exe','mqttx'],None,['gui']),
 'phpstudy':(['phpstudy_pro.exe','phpstudy.exe'],None,['gui']),
 'vmware':(['vmware.exe','vmware'],None,['gui']),
 'vmrun':(['vmrun.exe','vmrun'],None,['vm-management']),
 'mosquitto':(['mosquitto.exe','mosquitto'],['-h'],['version'])}
class Registry:
 def __init__(self,db):
  self.db=db;db.execute('CREATE TABLE IF NOT EXISTS tool_paths(name TEXT PRIMARY KEY,path TEXT NOT NULL)');db.commit();self.processes={}
 def path(self,name):
  names,_,_=TOOLS[name];row=self.db.execute('SELECT path FROM tool_paths WHERE name=?',(name,)).fetchone()
  if row:return row[0]
  for candidate in names:
   p=shutil.which(candidate)
   if p and not (name=='mqttx-cli' and Path(p).name=='MQTTX.exe'):return p
  from .discovery import candidates
  for folder,_ in candidates(name):
   for candidate in names:
    for directory in (folder,folder/"COM",folder/"support"):
     p=directory/candidate
     if p.is_file() and not (name=='mqttx-cli' and p.resolve().name=='MQTTX.exe'):return str(p)
  # Bounded known install folders only; never scan disks.
  for root in [os.environ.get('ProgramFiles',''),os.environ.get('ProgramFiles(x86)','')]:
   for folder in ('Wireshark','VMware/VMware Workstation','mosquitto'):
    for candidate in names:
     p=Path(root)/folder/candidate
     if p.is_file() and not (name=='mqttx-cli' and p.resolve().name=='MQTTX.exe'):return str(p)
  return None
 def configure(self,name,path):
  p=Path(path)
  if name not in TOOLS or not p.is_absolute() or not p.is_file() or p.name.lower() not in [x.lower() for x in TOOLS[name][0]]:raise ValueError('请选择该工具的有效绝对路径')
  with self.db:self.db.execute('INSERT OR REPLACE INTO tool_paths VALUES (?,?)',(name,str(p)))
  return self.detect(name)
 def detect(self,name):
  p=self.path(name);return dict(name=name,path=p,installed=bool(p and Path(p).is_file()),detected=bool(p and Path(p).is_file()),launchable=bool(p and 'gui' in TOOLS[name][2]),import_ready=any('import' in c or 'json' in c or 'xml' in c for c in TOOLS[name][2]),automatable=any(c in TOOLS[name][2] for c in ('offline-pcap','vm-management','offline-analysis','local-mqtt-confirmed')),verified=False,checked_at=__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),connected=False,capabilities=TOOLS[name][2],version=None,validation='未做真实工具验收')
 def get_version(self,name):
  p=self.path(name);args=TOOLS[name][1]
  if not p:raise ValueError('工具未安装或未配置')
  if args is None:
   from .discovery import candidates
   for folder,version in candidates(name):
    if version and Path(p).parent in (folder,folder/'COM',folder/'support'):return {'version':version,'source':'Windows installation metadata','connected':False}
   return {'version':None,'reason':'此工具未声明安全版本命令，不猜测版本'}
  try:r=subprocess.run([p,*args],capture_output=True,timeout=5)
  except subprocess.TimeoutExpired:raise ValueError('工具调用超时') from None
  if r.returncode:raise ValueError('版本读取失败')
  return {'version':redact((r.stdout+r.stderr).decode('utf-8','replace')[:2000]),'connected':False}
 def open_application(self,name):
  p=self.path(name)
  if not p or 'gui' not in TOOLS[name][2]:raise ValueError('GUI 启动不可用，请检查安装路径')
  if name=='ghidra':
   from .reverse import safe_run
   if os.name=='nt' and any(c in p for c in '&|<>^%!"\r\n'):raise ValueError('工具路径包含不支持字符')
  proc=subprocess.Popen([p],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  self.processes[name]=proc
  return {'started_pid':proc.pid,'connected':False,'note':'仅表示进程已创建，不代表工具连接成功'}
 def test_connection(self,name):return self.get_version(name)
 def supported_capabilities(self,name):return TOOLS[name][2]
 def health_check(self,name):return self.detect(name)
 def import_data(self,name,text):
  if 'analysis-json' not in TOOLS[name][2]:raise ValueError('请使用对应的 HTTP 或抓包导入入口')
  data=json.loads(text)
  if not isinstance(data,dict) or not isinstance(data.get('summary'),str) or not isinstance(data.get('source_time'),str):raise ValueError('分析 JSON 需包含 summary 和 source_time')
  def clean(value):
   if isinstance(value,str):return redact(value)
   if isinstance(value,list):return [clean(v) for v in value]
   if isinstance(value,dict):return {k:('[REDACTED]' if k.lower() in ('password','token','secret','authorization','cookie') else clean(v)) for k,v in value.items()}
   return value
  return clean(data)
 def all(self):return [self.detect(name) for name in TOOLS]
