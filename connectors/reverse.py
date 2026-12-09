"""Offline uploaded sample analysis; fixed bundled script and private scratch project."""
import base64,json,os,subprocess,tempfile,hashlib
from pathlib import Path
from research.core import redact

def safe_run(args,timeout):
 # Windows batch scripts are interpreted by cmd even with shell=False.
 if os.name=='nt' and any(any(c in str(a) for c in '&|<>^%!"\r\n') for a in args):raise ValueError('Windows 工具路径包含不支持的命令字符')
 try:return subprocess.run(args,capture_output=True,timeout=timeout)
 except subprocess.TimeoutExpired:raise ValueError('离线分析超时；没有形成成功结论') from None

def analyze(registry,encoded):
 raw=base64.b64decode(encoded,validate=True)
 if not 1<=len(raw)<=1024*1024 or not raw.startswith((b'MZ',b'\x7fELF')):raise ValueError('仅接受最大 1 MiB PE/ELF 文件，不执行样本')
 headless=registry.path('ghidra-headless')
 if not headless:raise ValueError('请配置 Ghidra analyzeHeadless')
 script=Path(__file__).resolve().parents[1]/'integrations/ghidra'
 with tempfile.TemporaryDirectory(prefix='secunpack-reverse-') as d:
  folder=Path(d);sample=folder/'sample.bin';sample.write_bytes(raw);out=folder/'analysis.json'
  r=safe_run([headless,str(folder),'SecUnpack','-import',str(sample),'-analysisTimeoutPerFile','60','-max-cpu','1','-scriptPath',str(script),'-postScript','SecUnpackExport.java',str(out)],120)
  if r.returncode or not out.is_file():raise ValueError('Ghidra 未成功导出；请检查版本、Java 与样本格式')
  if out.stat().st_size>4*1024*1024:raise ValueError('分析结果过大')
  result=registry.import_data('ghidra',out.read_text(encoding='utf-8'))
  result['sha256']=hashlib.sha256(raw).hexdigest();result['log']=redact((r.stdout+r.stderr).decode('utf-8','replace')[-8000:]);return result
