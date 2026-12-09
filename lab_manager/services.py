"""Bounded local service checks and owned Mosquitto lifecycle."""
import socket,subprocess,tempfile,time
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request,build_opener,HTTPRedirectHandler
class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None

def check_web(url):
 u=urlsplit(url)
 if u.scheme!='http' or u.hostname!='127.0.0.1' or u.username or u.password or u.fragment:raise ValueError('仅检查 http://127.0.0.1 本机站点')
 try:
  with build_opener(NoRedirect()).open(Request(url,method='HEAD'),timeout=3) as r:return {'reachable':True,'http_status':r.status,'url':url}
 except Exception:return {'reachable':False,'url':url,'reason':'HTTP 检查失败或服务重定向；不会访问外部地址'}

def check_port(port):
 port=int(port)
 if not 1<=port<=65535:raise ValueError('端口无效')
 try:
  with socket.create_connection(('127.0.0.1',port),2):return {'tcp_available':True,'port':port,'note':'TCP 可达不代表数据库或协议认证成功'}
 except OSError:return {'tcp_available':False,'port':port}

class Broker:
 def __init__(self):self.process=None;self.directory=None;self.port=None
 def status(self):return {'running':bool(self.process and self.process.poll() is None),'port':self.port,'host':'127.0.0.1'}
 def start(self,path,port=18883):
  port=int(port)
  if not 1024<=port<=65535:raise ValueError('实验端口需为 1024–65535')
  if self.status()['running']:return self.status()
  if not path or not Path(path).is_file():raise ValueError('未安装或未配置 Mosquitto')
  if check_port(port)['tcp_available']:raise ValueError('端口已占用，不接管已有 Broker')
  self.directory=tempfile.TemporaryDirectory(prefix='secunpack-mqtt-')
  conf=Path(self.directory.name)/'mosquitto.conf'
  conf.write_text(f'listener {port} 127.0.0.1\nallow_anonymous true\npersistence false\n',encoding='ascii')
  try:
   self.process=subprocess.Popen([path,'-c',str(conf)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));self.port=port
   for _ in range(30):
    if self.process.poll() is not None:raise ValueError('Mosquitto 启动失败')
    if check_port(port)['tcp_available']:return self.status()
    time.sleep(.1)
   raise ValueError('Mosquitto 启动超时')
  except Exception:self.stop();raise
 def stop(self):
  if self.process and self.process.poll() is None:
   self.process.terminate()
   try:self.process.wait(timeout=3)
   except subprocess.TimeoutExpired:self.process.kill();self.process.wait()
  self.process=None
  if self.directory:self.directory.cleanup();self.directory=None
  return self.status()
