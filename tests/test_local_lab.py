import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import unittest
from urllib.request import urlopen, Request
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "learning-paths" / "windows-behavior" / "labs" / "01-local-file-network"
SERVER = LAB / "scripts" / "server.py"
CLIENT = LAB / "scripts" / "client.py"
DEMO_FILE = LAB / "lab_data" / "demo_event.txt"


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class LocalLabIntegrationTests(unittest.TestCase):
    def test_server_and_client_are_loopback_only_and_complete(self):
        port = free_port()
        env = os.environ.copy()
        env["SECUNPACK_LAB_PORT"] = str(port)

        server = subprocess.Popen(
            [sys.executable, str(SERVER)],
            cwd=str(ROOT),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        try:
            ready = False
            deadline = time.time() + 8
            while time.time() < deadline:
                if server.poll() is not None:
                    output = server.stdout.read() if server.stdout else ""
                    self.fail(f"Server exited early: {output}")
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                        ready = True
                        break
                except OSError:
                    time.sleep(0.1)
            self.assertTrue(ready, "Local server did not become ready.")

            result = subprocess.run(
                [sys.executable, str(CLIENT)],
                cwd=str(ROOT),
                env=env,
                capture_output=True,
                text=True,
                timeout=8,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("[HTTP] Response: 200", result.stdout)
            self.assertTrue(DEMO_FILE.exists())
            content = DEMO_FILE.read_text(encoding="utf-8")
            self.assertIn("SecUnpack V0.1 demo file.", content)

            bad_request = Request(
                f"http://127.0.0.1:{port}/not-allowed",
                data=b"test",
                method="POST",
            )
            with self.assertRaises(HTTPError) as caught:
                urlopen(bad_request, timeout=2)
            self.assertEqual(caught.exception.code, 404)
        finally:
            server.terminate()
            try:
                server.wait(timeout=3)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait(timeout=3)
            if server.stdout is not None:
                server.stdout.close()
            if DEMO_FILE.exists():
                DEMO_FILE.unlink()
            data_dir = DEMO_FILE.parent
            if data_dir.exists() and not any(data_dir.iterdir()):
                data_dir.rmdir()


if __name__ == "__main__":
    unittest.main()
