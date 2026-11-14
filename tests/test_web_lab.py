import subprocess, sys, time, unittest
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "learning-paths/web-security/labs/01-local-web-security/app/server.py"
BASE = "http://127.0.0.1:8787"

class WebLabIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = subprocess.Popen([sys.executable, str(APP)], cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        ready = False
        deadline = time.time() + 7
        while time.time() < deadline:
            if cls.server.poll() is not None:
                output = cls.server.stdout.read() if cls.server.stdout else ""
                raise RuntimeError("Web lab exited: " + output)
            try:
                with urlopen(BASE + "/", timeout=0.3) as response:
                    if response.status == 200:
                        ready = True; break
            except Exception:
                time.sleep(0.1)
        if not ready:
            cls.server.terminate()
            raise RuntimeError("Web lab did not start on 127.0.0.1:8787")

    @classmethod
    def tearDownClass(cls):
        cls.server.terminate()
        try: cls.server.wait(timeout=3)
        except subprocess.TimeoutExpired:
            cls.server.kill(); cls.server.wait(timeout=3)

    def get(self, path):
        with urlopen(BASE + path, timeout=3) as response:
            return response.status, response.headers, response.read().decode("utf-8")

    def test_homepage(self):
        status, _, body = self.get("/")
        self.assertEqual(status, 200); self.assertIn("Web 安全入门实验", body)

    def test_cookie_flags(self):
        status, headers, body = self.get("/session")
        cookie = headers.get("Set-Cookie", "")
        self.assertEqual(status, 200)
        self.assertIn("HttpOnly", cookie); self.assertIn("SameSite=Lax", cookie)
        self.assertIn("secunpack_demo=", cookie); self.assertIn("演示会话已创建", body)
        from http.cookiejar import CookieJar
        from urllib.request import build_opener, HTTPCookieProcessor
        jar = CookieJar()
        opener = build_opener(HTTPCookieProcessor(jar))
        opener.open(BASE + "/session", timeout=3).read()
        status_page = opener.open(BASE + "/session/status", timeout=3).read().decode("utf-8")
        self.assertIn("服务器找到了对应的内存会话状态", status_page)

    def test_parameterized_query_page(self):
        status, _, body = self.get("/sqli?" + urlencode({"q":"notebook"}))
        self.assertEqual(status, 200); self.assertIn("notebook", body)
        self.assertIn("WHERE name = ?", body)

    def test_local_sqli_demo_contrasts_unsafe_and_parameterized(self):
        demo = "x' OR '1'='1"
        status, _, body = self.get("/sqli?" + urlencode({"q": demo}))
        self.assertEqual(status, 200)
        self.assertIn("notebook", body)
        self.assertIn("keyboard", body)
        # The secure parameterized query returns no matching product for the full input value.
        self.assertIn("没有匹配记录", body)

    def test_xss_safe_output_escapes_markup(self):
        status, _, body = self.get("/xss?" + urlencode({"q":"<b>hello</b>"}))
        self.assertEqual(status, 200)
        self.assertIn("&lt;b&gt;hello&lt;/b&gt;", body)
        self.assertIn("<b>hello</b>", body)

    def test_unknown_route_404(self):
        try: urlopen(BASE + "/not-found", timeout=3)
        except HTTPError as exc: self.assertEqual(exc.code, 404)
        else: self.fail("Expected HTTP 404")

if __name__ == "__main__": unittest.main()
