"""SecUnpack V0.1 local-only demonstration client.

Creates one fixed demo file in this lab's own lab_data folder and sends
one fixed message to 127.0.0.1. No external host or user-supplied path.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError
import os

LAB_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = LAB_DIR / "lab_data"
DEMO_FILE = DATA_DIR / "demo_event.txt"
HOST = "127.0.0.1"
DEFAULT_PORT = 8765
MESSAGE = b"SecUnpack demo: local process and file behavior observation."


def get_port() -> int:
    raw = os.environ.get("SECUNPACK_LAB_PORT", str(DEFAULT_PORT))
    try:
        port = int(raw)
    except ValueError as exc:
        raise SystemExit("SECUNPACK_LAB_PORT must be an integer.") from exc
    if not 1024 <= port <= 65535:
        raise SystemExit("SECUNPACK_LAB_PORT must be between 1024 and 65535.")
    return port


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    DEMO_FILE.write_text(
        "SecUnpack V0.1 demo file.\n"
        "This file contains no personal data or credentials.\n",
        encoding="utf-8",
    )
    print(f"[FILE] Created: {DEMO_FILE}")

    port = get_port()
    url = f"http://{HOST}:{port}/event"
    request = Request(
        url,
        data=MESSAGE,
        headers={"Content-Type": "text/plain; charset=utf-8"},
        method="POST",
    )
    print(f"[HTTP] Sending one fixed message to {HOST}:{port}")
    try:
        with urlopen(request, timeout=3) as response:
            response_body = response.read(1024).decode("utf-8", errors="replace")
            print(f"[HTTP] Response: {response.status}")
            print(f"[HTTP] Body: {response_body.strip()}")
    except URLError as exc:
        raise SystemExit(
            "Could not reach the local lab server. Start server.py in another "
            "terminal and confirm both processes use the same port."
        ) from exc

    print("[DONE] Local-only lab completed.")


if __name__ == "__main__":
    main()
