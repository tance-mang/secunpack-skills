import subprocess,sys,socket,time
from pathlib import Path
class Lab:
    def __init__(self):self.process=None
    def status(self):return {'running':bool(self.process and self.process.poll() is None),'url':'http://127.0.0.1:8787/'}
    def start(self):
        if self.status()['running']:return self.status()
        with socket.socket() as s:
            try:s.bind(('127.0.0.1',8787))
            except OSError:raise ValueError('8787 端口占用；不会接管其他进程')
        path=Path(__file__).resolve().parents[1]/'learning-paths/web-security/labs/01-local-web-security/app/server.py'
        self.process=subprocess.Popen([sys.executable,str(path)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        for _ in range(30):
            if self.process.poll() is not None:raise ValueError('实验启动失败')
            try:
                with socket.create_connection(('127.0.0.1',8787),.1):return self.status()
            except OSError:time.sleep(.1)
        self.stop();raise ValueError('实验启动超时')
    def stop(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:self.process.kill();self.process.wait()
        self.process=None;return self.status()
