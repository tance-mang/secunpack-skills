"""Local UI adapter. No arbitrary command or file-read endpoint."""
import json
import secrets
import subprocess
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from .core import Store
from .validation import verify

MAX_BODY = 2 * 1024 * 1024
ROOT = Path(__file__).resolve().parent


def server(path, port=8790):
    token = secrets.token_urlsafe(32)
    from .bridge import Bridge
    bridge = Bridge()
    from .provider import Provider
    provider = Provider()
    from .connectors import Connector
    from .lab import Lab
    connectors={name:Connector(name) for name in ("nuclei","tshark")}
    lab=Lab()
    from lab_manager.services import Broker
    broker=Broker()
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args): pass
        def reply(self, status, data, mime='application/json'):
            raw = (json.dumps(data,ensure_ascii=False) if mime == 'application/json' else data).encode()
            self.send_response(status); self.send_header('Content-Type',mime+'; charset=utf-8')
            self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers(); self.wfile.write(raw)
        def host_ok(self): return self.headers.get('Host') == f'127.0.0.1:{self.server.server_port}'
        def do_GET(self):
            if not self.host_ok(): self.reply(403,{'error':'非法 Host'}); return
            if self.path in ('/','/app.js','/setup.js','/style.css'):
                name,mime = {'/':('index.html','text/html'),'/app.js':('app.js','text/javascript'),'/setup.js':('setup.js','text/javascript'),'/style.css':('style.css','text/css')}[self.path]
                self.reply(200,(ROOT/'ui'/name).read_text(encoding='utf-8'),mime);return
            if self.path == '/api/state':
                s=Store(path)
                try:self.reply(200,dict(token=token,records=s.records()))
                finally:s.db.close()
            else:self.reply(404,{'error':'页面不存在'})
        def do_POST(self):
            origin=f'http://127.0.0.1:{self.server.server_port}'
            bridge_request = self.path in ('/bridge/health','/bridge/records')
            authorized = bridge.authenticate(self.headers) if bridge_request else self.headers.get('Origin') == origin and self.headers.get('X-CSRF-Token') == token
            if not self.host_ok() or not authorized:
                self.reply(403,{'error':'非法写请求'});return
            try:
                size=int(self.headers.get('Content-Length','0'))
                if size <= 0 or size > MAX_BODY: self.reply(413,{'error':'文件或请求超过 2 MiB'});return
                if self.headers.get('Content-Type') != 'application/json': raise ValueError('需要 JSON 请求')
                data=json.loads(self.rfile.read(size))
                if not isinstance(data,dict): raise ValueError('请求必须为对象')
                s=Store(path)
                try: result=self.action(s,data)
                finally:s.db.close()
                self.reply(200,{'result':result})
            except (ValueError,KeyError,TypeError,OSError,subprocess.TimeoutExpired) as exc:self.reply(400,{'error':str(exc)})
        def action(self,s,d):
            action=self.path
            from .workflow import Workflow
            flow=Workflow(s)
            if action == '/api/workflow-create': return flow.create(int(d['task']),int(d['finding']),int(d['policy']),d['case'])
            if action == '/api/workflow-step': return flow.advance(int(d['id']),d.get('confirmed') is True)
            if action == '/api/workflow-control': return flow.control(int(d['id']),d['action'])
            if action == '/api/evidence-report':
                from .reports import report
                return report(s,int(d['id']),d.get('format','markdown'))
            if action == '/api/skills':
                return [{'name':p.parent.name,'markdown':p.read_text(encoding='utf-8-sig')} for p in sorted((ROOT.parent/'skills').glob('*/SKILL.md'))]
            if action == '/api/ai-test':
                if not provider.config: raise ValueError('请先配置 Provider')
                provider.pending='Connection test only. Reply OK.'
                return provider.send()
            if action == '/api/ai-cancel': provider.pending=None; return {'cancelled':True}

            from connectors.registry import Registry
            from lab_manager.registry import Manager
            registry=Registry(s.db); manager=Manager(s.db,registry)
            if action == "/api/service-web":
                from lab_manager.services import check_web
                return check_web(d['url'])
            if action == "/api/service-port":
                from lab_manager.services import check_port
                return check_port(d['port'])
            if action == "/api/broker-start": return broker.start(registry.path('mosquitto'),d.get('port',18883))
            if action == "/api/broker-stop": return broker.stop()
            if action == "/api/broker-status": return broker.status()
            if action == "/api/reverse":
                from connectors.reverse import analyze
                s.get(int(d['task']),'task')
                result=analyze(registry,d['data'])
                with s.db: ident=s.add('analysis',{'task':int(d['task']),'tool':'ghidra','data':result})
                return {'evidence':ident,'analysis':result}
            if action == "/api/mqtt":
                from connectors.mqtt import execute
                s.get(int(d["task"]),"task")
                if s.get(int(d["task"]),"task")["status"] != "active": raise ValueError("任务已暂停")
                result=execute(registry,d)
                with s.db: s.add("mqtt",{"task":int(d["task"]),"result":result})
                return result
            if action == "/api/center-list": return registry.all()
            if action == "/api/center-config": return registry.configure(d["name"],d["path"])
            if action == "/api/center-open": return registry.open_application(d["name"])
            if action == "/api/center-test": return registry.test_connection(d["name"])
            if action == "/api/center-import":
                s.get(int(d["task"]),"task")
                result=registry.import_data(d["name"],d["text"])
                with s.db: ident=s.add("analysis",{"task":int(d["task"]),"tool":d["name"],"data":result})
                return {"evidence":ident}
            if action == "/api/labs-templates": return json.loads((ROOT.parent/"lab_manager/templates/catalog.json").read_text(encoding="utf-8"))
            if action == "/api/labs-list": return manager.list()
            if action == "/api/labs-save": return manager.save(d["data"],d.get("id"))
            if action == "/api/labs-copy": return manager.save(manager.get(d["id"]))
            if action == "/api/labs-delete": return manager.delete(d["id"])
            if action == "/api/labs-vm": return manager.vm(d["id"],d["action"],d.get("snapshot",""),d.get("confirmation"))
            if action == '/api/lab-start': return lab.start()
            if action == '/api/lab-stop': return lab.stop()
            if action == '/api/lab-status': return lab.status()
            if action == '/api/tool-config': return connectors[d['name']].configure(d['path'])
            if action == '/api/tool-test': return connectors[d['name']].test_connection()
            if action in ('/api/pcap','/api/pcap-parse','/api/pcap-export'):
                from .captures import Captures
                captures=Captures(s)
                connectors['tshark'].path=registry.path('tshark')
                if action == '/api/pcap-export':return captures.export(int(d['id']),d.get('confirmed'))
                if action == '/api/pcap-parse':return captures.parse(int(d['id']),connectors['tshark'],d.get('protocol','all'))
                return captures.import_data(int(d['task']),d['data'],connectors['tshark'],d.get('protocol','all'))
            if action == '/api/ai-config': return provider.configure(d)
            if action == '/api/ai-preview': return provider.preview(s.get(int(d['finding']),'finding'))
            if action == '/api/ai-send': return provider.send()
            if action == '/api/ai-off': provider.config=None; provider.pending=None; return {'enabled':False}
            if action == '/api/pair': return bridge.pair()
            if action == '/api/unpair': bridge.disconnect(); return bridge.status()
            if action == '/api/bridge-status': return bridge.status()
            if action == '/bridge/health':
                import time
                bridge.last_seen=time.time(); return bridge.status()
            if action == '/bridge/records': return bridge.receive(s,d)
            if action == '/api/tools':return registry.all()
            if action == '/api/task':return s.task(d['title'],d['authorization'],d['scope'],d.get('prohibited',[]))
            if action == '/api/edit':
                t=s.get(d['task'],'task')
                if d['status'] not in ('active','paused','closed'):raise ValueError('状态无效')
                if not d['title'].strip():raise ValueError('标题不能为空')
                t.update(title=d['title'],status=d['status'])
                with s.db:s.db.execute('UPDATE records SET data=? WHERE id=?',(json.dumps(t,ensure_ascii=False),int(d['task'])))
                return t
            if action == '/api/import':
                if d['format'] == 'burp-xml': return s.ingest_burp_summary(int(d['task']),d['text'])
                return s.ingest(int(d['task']),d['text'],d['format'])
            if action == '/api/environment':
                import platform
                return {'python':platform.python_version(),'platform':platform.system(),'listener':'127.0.0.1','ai_optional':True,'database':'本机 SQLite'}
            if action == '/api/policy':return s.policy(int(d['task']),d['text'])
            if action in ('/api/verify','/api/retest'):return verify(s,int(d['finding']),d['case'],action.endswith('retest'))
            if action == '/api/check':return s.check(int(d['finding']),int(d['policy']))
            if action == '/api/report':return s.report(int(d['finding']),int(d['policy']))
            if action == '/api/demo':
                folder=ROOT.parent/'examples/research'
                task=s.task(**json.loads((folder/'task.json').read_text(encoding='utf-8-sig')))
                ids=s.ingest(task,(folder/'nuclei.jsonl').read_text(encoding='utf-8-sig'),'nuclei')
                policy=s.policy(task,(folder/'policy.json').read_text(encoding='utf-8-sig'))
                return dict(task=task,findings=ids,policy=policy)
            raise ValueError('不支持的操作')
    class LocalServer(HTTPServer):
        def server_close(self):
            lab.stop()
            broker.stop()
            super().server_close()
    return LocalServer(('127.0.0.1',port),Handler)

if __name__ == '__main__':
    import webbrowser
    http=server('research-local.sqlite'); webbrowser.open('http://127.0.0.1:8790/')
    try:http.serve_forever()
    except KeyboardInterrupt:pass
    finally:http.server_close()
