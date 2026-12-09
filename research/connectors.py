import base64,shutil,subprocess,tempfile,json
from pathlib import Path
class Connector:
    def __init__(self,name):self.name=name;self.path=shutil.which(name)
    def detect(self):return {'installed':bool(self.path),'path':self.path}
    def configure(self,path):
        p=Path(path)
        if not p.is_absolute() or not p.is_file() or p.name.lower() not in (self.name,self.name+'.exe'):raise ValueError('请选择正确工具可执行文件的绝对路径')
        self.path=str(p);return self.detect()
    def version(self):
        if not self.path:raise ValueError('未安装工具，请选择安装路径')
        r=subprocess.run([self.path,'--version' if self.name=='tshark' else '-version'],capture_output=True,timeout=5)
        if r.returncode:raise ValueError('工具版本调用失败')
        return (r.stdout+r.stderr).decode('utf-8','replace')[:1000]
    def capabilities(self):return ['offline-pcap'] if self.name=='tshark' else ['json-import','no-active-scan']
    def test_connection(self):return {'version':self.version(),'connected':False,'functional_test':'version command only'}
    def disconnect(self):return {'connected':False,'note':'无持久进程或连接'}
    def import_data(self,data,protocol='all'):
        if self.name!='tshark':raise ValueError('Nuclei 使用统一 JSON 导入')
        if protocol not in ('all','dns','tcp','http','icmp','mqtt'):raise ValueError('不支持的协议过滤')
        self.version();raw=base64.b64decode(data,validate=True)
        if len(raw)>1024*1024 or raw[:4] not in (b'\xd4\xc3\xb2\xa1',b'\xa1\xb2\xc3\xd4',b'\x0a\x0d\x0d\x0a',b'\x4d\x3c\xb2\xa1',b'\xa1\xb2\x3c\x4d'):raise ValueError('非支持的 pcap/pcapng，或超过 1 MiB')
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'input.pcap';p.write_bytes(raw)
            args=[self.path,'-n','-r',str(p),'-c','1000','-T','fields']
            if protocol!='all':args+=['-Y',protocol]
            for field in ('frame.time_epoch','_ws.col.Protocol','ip.src','ip.dst','tcp.srcport','tcp.dstport','udp.srcport','udp.dstport'):args+=['-e',field]
            r=subprocess.run(args,capture_output=True,timeout=15)
        if r.returncode:raise ValueError('TShark 拒绝抓包格式')
        return {'columns':['time','protocol','src','dst','tcp_src','tcp_dst','udp_src','udp_dst'],'rows':[line.split('\t') for line in r.stdout.decode('utf-8','replace').splitlines()[:1000]]}
