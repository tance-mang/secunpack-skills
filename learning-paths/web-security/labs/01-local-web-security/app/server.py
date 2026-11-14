"""SecUnpack V0.2 intentionally vulnerable local teaching app.

SAFETY: binds only to 127.0.0.1; fictional in-memory SQLite data;
no external requests, file upload, real authentication, or arbitrary SQL.
Do not expose this app to LAN or internet.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import html
import secrets
import sqlite3

HOST = "127.0.0.1"
PORT = 8787
MAX_QUERY_LENGTH = 120
SESSIONS = {}


def init_db():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE products (name TEXT NOT NULL, category TEXT NOT NULL)")
    db.executemany(
        "INSERT INTO products (name, category) VALUES (?, ?)",
        [("notebook", "stationery"), ("pencil", "stationery"),
         ("mouse", "electronics"), ("keyboard", "electronics")],
    )
    db.commit()
    return db


DB = init_db()


def page(title, body):
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:900px;margin:36px auto;padding:0 18px;line-height:1.65;background:#101018;color:#eee}}
a{{color:#b9a3ff}} code,pre{{background:#222230;padding:3px 6px;border-radius:5px;overflow-wrap:anywhere}}
section{{background:#1b1b28;border:1px solid #39394b;border-radius:12px;padding:16px;margin:16px 0}}
input{{padding:9px;width:min(440px,90%);border-radius:6px;border:1px solid #777}}
button{{padding:9px 14px;border:0;border-radius:6px;cursor:pointer}}
.safe{{border-left:4px solid #55c99a}} .unsafe{{border-left:4px solid #e58a8a}}
.small{{color:#bbb;font-size:.92rem}}
</style></head><body>
<header><p><a href="/">SecUnpack V0.2 首页</a></p><h1>{html.escape(title)}</h1></header>
{body}<footer class="small"><hr><p>仅限本机教学：127.0.0.1:{PORT}。虚构数据，不要部署或对外暴露。</p></footer>
</body></html>"""


class Handler(BaseHTTPRequestHandler):
    server_version = "SecUnpackWebLab/0.2"

    def send_html(self, content, status=200, headers=None):
        data = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        if headers:
            for key, value in headers.items():
                self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query, keep_blank_values=True)
        if parsed.path == "/":
            body = """<section><h2>本地教学导航</h2><ul>
<li><a href="/session">Cookie 与 Session 演示</a></li>
<li><a href="/sqli">SQL 注入根因与参数化查询对照</a></li>
<li><a href="/xss">反射型 XSS 与输出编码对照</a></li>
</ul></section><section><h2>实验范围</h2><p>本应用仅绑定 127.0.0.1，数据为虚构内容。</p></section>"""
            self.send_html(page("Web 安全入门实验", body)); return

        if parsed.path == "/session":
            token = secrets.token_urlsafe(18)
            SESSIONS[token] = {"purpose": "demo", "note": "fictional in-memory session"}
            body = ("<section><h2>演示会话已创建</h2>"
                    "<p>服务器在内存中保存了一个随机会话标识对应的虚构状态。</p>"
                    "<p>浏览器持有的 Cookie 只包含会话标识，不包含个人资料。</p>"
                    "<p><a href='/session/status'>检查服务器是否识别当前演示会话</a></p>"
                    "<p>可在浏览器开发者工具中查看 Cookie 属性。本地 HTTP 教学环境未设置 Secure；生产环境应使用 HTTPS 并正确设置 Secure。</p></section>")
            headers = {"Set-Cookie": f"secunpack_demo={token}; HttpOnly; SameSite=Lax; Path=/"}
            self.send_html(page("Cookie 与 Session", body), headers=headers); return

        if parsed.path == "/session/status":
            cookie_header = self.headers.get("Cookie", "")
            token = ""
            for part in cookie_header.split(";"):
                key, sep, value = part.strip().partition("=")
                if sep and key == "secunpack_demo":
                    token = value
                    break
            known = bool(token and token in SESSIONS)
            message = "服务器找到了对应的内存会话状态。" if known else "没有找到有效的演示会话。先访问创建演示会话页面。"
            body = f"<section><h2>会话检查</h2><p>{message}</p><p>只显示检查结果，不回显会话标识。</p></section>"
            self.send_html(page("Session 状态", body)); return

        if parsed.path == "/sqli":
            term = params.get("q", [""])[0][:MAX_QUERY_LENGTH]
            # Intentionally vulnerable query: local-only teaching demonstration.
            unsafe_sql = "SELECT name, category FROM products WHERE name = '" + term + "'"
            try:
                unsafe_rows = DB.execute(unsafe_sql).fetchall()
                unsafe_error = ""
            except sqlite3.Error:
                unsafe_rows = []
                unsafe_error = "查询语法错误（详细数据库信息不向页面暴露）"
            safe_rows = DB.execute(
                "SELECT name, category FROM products WHERE name = ?", (term,)
            ).fetchall()

            def render_rows(rows):
                if not rows: return "<li>没有匹配记录</li>"
                return "".join(f"<li>{html.escape(n)} — {html.escape(c)}</li>" for n,c in rows)

            body = f"""<section><h2>输入（最多 120 字符）</h2>
<form method="GET" action="/sqli"><input name="q" maxlength="{MAX_QUERY_LENGTH}" value="{html.escape(term, quote=True)}" placeholder="例如 notebook"><button>查询</button></form>
<p class="small">只对本地虚构产品表执行固定 SELECT，没有任意 SQL 执行接口。</p></section>
<section class="unsafe"><h2>脆弱查询（教学对照）</h2><p>用户输入被直接拼接进 SQL 命令结构。</p><pre>{html.escape(unsafe_sql)}</pre><p>{html.escape(unsafe_error)}</p><ul>{render_rows(unsafe_rows)}</ul></section>
<section class="safe"><h2>安全查询（参数化）</h2><p>SQL 结构与输入值分开传递。</p><pre>SELECT name, category FROM products WHERE name = ?</pre><ul>{render_rows(safe_rows)}</ul></section>"""
            self.send_html(page("SQL 注入与参数化查询", body)); return

        if parsed.path == "/xss":
            term = params.get("q", [""])[0][:MAX_QUERY_LENGTH]
            # Intentionally unsafe reflection: local-only, no script or external requests.
            unsafe_fragment = f"<div class='unsafe'><h3>脆弱输出（教学对照）</h3><p>{term}</p></div>"
            safe_fragment = ("<div class='safe'><h3>安全输出（HTML 转义）</h3><p>"
                             + html.escape(term) + "</p></div>")
            body = f"""<section><h2>输入（最多 120 字符）</h2>
<form method="GET" action="/xss"><input name="q" maxlength="{MAX_QUERY_LENGTH}" value="{html.escape(term, quote=True)}" placeholder="输入普通文本或无害 HTML 标记"><button>显示</button></form>
<p class="small">仅观察 HTML 解析差异，不包含读取 Cookie、发送数据或外部资源加载行为。</p></section>
<section>{unsafe_fragment}</section><section>{safe_fragment}</section>
<section><h2>修复示例</h2><pre>html.escape(user_input)</pre><p>生产环境优先使用自动转义模板，并按输出上下文编码。</p></section>"""
            self.send_html(page("反射型 XSS 与输出编码", body)); return

        self.send_html(page("Not Found", "<section>路径不存在。<a href='/'>返回首页</a></section>"), 404)

    def log_message(self, fmt, *args):
        print("[HTTP] " + (fmt % args), flush=True)


def main():
    server = HTTPServer((HOST, PORT), Handler)
    print(f"[READY] Local Web lab at http://{HOST}:{PORT}/")
    print("[SCOPE] 127.0.0.1 only. Do not expose this app. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[STOP] Web lab stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
