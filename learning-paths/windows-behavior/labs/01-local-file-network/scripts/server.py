"""SecUnpack V0.1 local-only demonstration server.

Safety properties:
- Binds only to IPv4 loopback (127.0.0.1).
- Accepts only POST /event.
- Limits request body to 4096 bytes.
- Does not write received data to disk.
- Uses only Python's standard library.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer
import os

HOST = "127.0.0.1"
DEFAULT_PORT = 8765
MAX_BODY = 4096


def get_port() -> int:
    raw = os.environ.get("SECUNPACK_LAB_PORT", str(DEFAULT_PORT))
    try:
        port = int(raw)
    except ValueError as exc:
        raise SystemExit("SECUNPACK_LAB_PORT must be an integer.") from exc
    if not 1024 <= port <= 65535:
        raise SystemExit("SECUNPACK_LAB_PORT must be between 1024 and 65535.")
    return port


class Handler(BaseHTTPRequestHandler):
    server_version = "SecUnpackLocalLab/0.1"

    def do_POST(self):
        if self.path != "/event":
            self.send_error(404, "Only POST /event is available.")
            return

        raw_length = self.headers.get("Content-Length", "")
        try:
            length = int(raw_length)
        except ValueError:
            self.send_error(400, "A valid Content-Length is required.")
            return

        if length < 0 or length > MAX_BODY:
            self.send_error(413, "Request body is too large.")
            return

        body = self.rfile.read(length)
        message = body.decode("utf-8", errors="replace")
        print(f"[RECEIVED] {message!r}", flush=True)

        response = b"SecUnpack local lab received the fixed demo event.\n"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def log_message(self, fmt, *args):
        print("[HTTP] " + (fmt % args), flush=True)


def main():
    port = get_port()
    server = HTTPServer((HOST, port), Handler)
    print(f"[READY] Listening on http://{HOST}:{port}", flush=True)
    print("[SCOPE] Loopback only. Press Ctrl+C to stop.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[STOP] Local lab server stopped.", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
