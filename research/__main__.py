import argparse
import html
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from .core import Store, redact


def server(path, port=8790):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.headers.get('Host') != f'127.0.0.1:{self.server.server_port}':
                self.send_error(403); return
            store = Store(path)
            try:
                if self.path.startswith('/report/'):
                    _, _, finding, policy = self.path.split('/')
                    content = store.report(int(finding), int(policy))
                elif self.path == '/':
                    content = json.dumps(store.records(), ensure_ascii=False, indent=2)
                else:
                    self.send_error(404); return
                body = ('<!doctype html><meta charset="utf-8"><title>SecUnpack 本地研究</title><h1>SecUnpack V0.3</h1><p>研究任务 · 漏洞记录 · 平台规则 · 报告查看</p><p>使用命令行导入；报告地址 /report/漏洞ID/规则ID</p><pre>' + html.escape(redact(content)) + '</pre>').encode()
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Content-Security-Policy', "default-src 'none'; frame-ancestors 'none'")
                self.send_header('Cache-Control', 'no-store')
                self.end_headers(); self.wfile.write(body)
            except (ValueError, TypeError): self.send_error(400)
            finally: store.db.close()
    return HTTPServer(('127.0.0.1', port), Handler)


def main():
    p = argparse.ArgumentParser(description='SecUnpack 离线研究工作流')
    p.add_argument('--db', default='research-local.sqlite')
    sub = p.add_subparsers(dest='command', required=True)
    t = sub.add_parser('task'); t.add_argument('file')
    i = sub.add_parser('import'); i.add_argument('task', type=int); i.add_argument('format'); i.add_argument('file')
    r = sub.add_parser('policy'); r.add_argument('task', type=int); r.add_argument('file')
    for name in ('check','report'):
        r = sub.add_parser(name); r.add_argument('finding', type=int); r.add_argument('policy', type=int)
    r = sub.add_parser('review'); r.add_argument('finding', type=int); r.add_argument('status'); r.add_argument('reviewer'); r.add_argument('rationale')
    for name in ('verify', 'retest'):
        r = sub.add_parser(name); r.add_argument('finding',type=int); r.add_argument('case',choices=('sqli','xss'))
    r = sub.add_parser('export'); r.add_argument('finding',type=int)
    sub.add_parser('list'); sub.add_parser('serve')
    a = p.parse_args()
    if a.command == 'serve':
        s = server(a.db)
        print('http://127.0.0.1:8790/', flush=True)
        try: s.serve_forever()
        except KeyboardInterrupt: pass
        finally: s.server_close()
        return
    store = Store(a.db)
    try:
        from pathlib import Path
        data = Path(a.file).read_text(encoding='utf-8-sig') if hasattr(a,'file') else None
        if a.command == 'task': result = store.task(**json.loads(data))
        elif a.command == 'import': result = store.ingest(a.task,data,a.format)
        elif a.command == 'policy': result = store.policy(a.task,data)
        elif a.command == 'review': result = store.review(a.finding,a.status,a.reviewer,a.rationale)
        elif a.command in ('verify','retest'):
            from .validation import verify
            result = verify(store,a.finding,a.case,a.command == 'retest')
        elif a.command == 'export':
            from .validation import export
            result = export(store,a.finding)
        elif a.command == 'check': result = store.check(a.finding,a.policy)
        elif a.command == 'report': result = store.report(a.finding,a.policy)
        else: result = store.records()
        print(result if isinstance(result,str) else json.dumps(result,ensure_ascii=False,indent=2))
    except (ValueError,OSError) as exc: p.exit(2, str(exc)+'\n')
    finally: store.db.close()

if __name__ == '__main__': main()
