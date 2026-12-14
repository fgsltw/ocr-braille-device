"""SSH 포워딩으로 연결하는 선택형 노트북 음성 패널."""
import json
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

COMMANDS = {"capture", "next", "prev", "repeat", "reset", "auto_start", "auto_stop"}


class VoicePanel:
    def __init__(self, events, port=8765):
        self.events = events
        self.state = {}
        self.lock = threading.Lock()
        self.until = 0
        self.owner = None
        self.mask = None
        self.keys = deque(maxlen=16)
        self.document = ""
        self.version = 0
        self.update("촬영 준비")
        self.html = Path(__file__).with_name("voice.html").read_bytes()
        self.server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
        self.server.panel = self
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def update(self, message, nav=None, auto=False, guide=None, finished=False):
        cell = nav.current if nav else None
        self.state = dict(document=self.document, version=self.version, seq=self.state.get("seq", 0) + 1, message=message, guide=guide,
                          char=cell.source.rsplit(":", 1)[0] if cell else "",
                          dots=cell.raised if cell and not finished else [], auto=auto, finished=finished,
                          index=nav.index + 1 if cell else 0,
                          count=len(nav.cells) if cell else 0)

    def sync(self, client, mask):
        with self.lock:
            now = time.monotonic()
            expired = now >= self.until
            if not expired and self.owner != client:
                return None
            if expired:
                self.keys.clear()
            self.owner = client
            self.until = now + 3 if mask is not None else 0
            if mask != self.mask or (expired and mask is not None):
                self.mask = mask
                self.events.put(("panel_cell", mask))
            keys = list(self.keys) if mask is not None else []
            self.keys.clear()
            return keys

    def forward(self, event):
        with self.lock:
            if self.mask is None or time.monotonic() >= self.until:
                return False
            self.keys.append(event)
            return True

    def close(self):
        self.server.shutdown()
        self.server.server_close()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def allowed(self):
        port = self.server.server_port
        host = self.headers.get("Host")
        origin = self.headers.get("Origin")
        return (host in (f"127.0.0.1:{port}", f"localhost:{port}")
                and origin in (None, "http://" + host)
                and self.headers.get("Sec-Fetch-Site") in (None, "none", "same-origin"))

    def reply(self, data, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if not self.allowed():
            return self.send_error(403)
        panel = self.server.panel
        if self.path == "/":
            self.reply(panel.html, "text/html")
        elif self.path == "/state" and self.headers.get("X-Panel") == "1":
            self.reply(json.dumps(panel.state).encode(), "application/json")
        else:
            self.send_error(404)

    def do_POST(self):
        if not self.allowed() or self.headers.get("X-Panel") != "1":
            return self.send_error(403)
        cmd = self.path[1:]
        if cmd.startswith("sync/"):
            fields = cmd.split("/")
            if len(fields) != 3 or not fields[1].isalnum() or len(fields[1]) > 48:
                return self.send_error(400)
            value = fields[2]
            if value != "off" and value not in {str(n) for n in range(64)}:
                return self.send_error(400)
            keys = self.server.panel.sync(fields[1], None if value == "off" else int(value))
            if keys is None:
                return self.send_error(409)
            return self.reply(json.dumps(keys).encode(), "application/json")
        if cmd == "text":
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 1200:
                    raise ValueError
                text = self.rfile.read(size).decode("utf-8").strip()
                if not text or len(text) > 300 or not text.isprintable() and any(
                    not c.isprintable() and c not in "\n\t\r" for c in text
                ):
                    raise ValueError
            except ValueError:
                return self.send_error(400)
        elif cmd not in COMMANDS or self.path != "/" + cmd:
            return self.send_error(400)
        panel = self.server.panel
        if panel.events.qsize() >= 5 or panel.state["message"] == "촬영 중":
            return self.send_error(409)
        if cmd == "text":
            panel.events.put(("text", text))
            return self.reply(b"{}", "application/json")
        panel.events.put("voice_" + cmd if cmd in {"capture", "next", "prev", "reset", "repeat"} else cmd)
        self.reply(b"{}", "application/json")
