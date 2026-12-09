"""Explicit local MQTTX CLI operations, bounded lifetime, no password arguments."""
import subprocess
from research.core import redact

def execute(registry,data):
 if data.get('confirmed') is not True:raise ValueError('请确认 Broker、Topic 与操作参数')
 if data.get('host')!='127.0.0.1':raise ValueError('当前仅支持本机实验 Broker')
 action=data.get('action');version=data.get('version','5.0');qos=int(data.get('qos',0));port=int(data.get('port',1883));topic=data.get('topic','')
 if action not in ('conn','pub','sub') or version not in ('3.1','3.1.1','5.0') or qos not in (0,1,2) or not 1<=port<=65535:raise ValueError('MQTT 参数无效')
 if action!='conn' and (not isinstance(topic,str) or not topic or len(topic)>256 or '\0' in topic):raise ValueError('Topic 无效')
 path=registry.path('mqttx-cli')
 if not path:raise ValueError('未配置 MQTTX CLI，GUI 不代表 CLI 已安装')
 args=[path,action,'-h','127.0.0.1','-p',str(port),'-V',version]
 if action!='conn':args+=['-t',topic,'-q',str(qos)]
 if action=='pub':
  message=data.get('message','')
  if not isinstance(message,str) or len(message)>4096:raise ValueError('消息过大')
  args+=['-m',message]
 try:
  r=subprocess.run(args,capture_output=True,timeout=8)
  return {'exit_code':r.returncode,'output':redact((r.stdout+r.stderr).decode('utf-8','replace')[:16000]),'verified':False}
 except subprocess.TimeoutExpired as e:
  return {'status':'bounded-session-ended','output':redact((e.stdout or b'').decode('utf-8','replace')[:16000]),'verified':False,'note':'限时结束不等于连接成功，请核对工具输出'}
