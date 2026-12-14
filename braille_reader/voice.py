"""SSH 포워딩으로 연결하는 선택형 노트북 음성 패널."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

COMMANDS = {"capture", "next", "prev", "repeat", "reset", "auto_start", "auto_stop"}


class VoicePanel:
    def __init__(self, events, port=8765):
        self.events = events
        self.state = {}
        self.update("촬영 준비")
        self.html = Path(__file__).with_name("voice.html").read_bytes()
        self.server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
        self.server.panel = self
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def update(self, message, nav=None, auto=False):
        cell = nav.current if nav else None
        self.state = dict(seq=self.state.get("seq", 0) + 1, message=message,
                          char=cell.source.rsplit(":", 1)[0] if cell else "",
                          dots=cell.raised if cell else [], auto=auto,
                          index=nav.index + 1 if cell else 0,
                          count=len(nav.cells) if cell else 0)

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
        if cmd not in COMMANDS or self.path != "/" + cmd:
            return self.send_error(400)
        panel = self.server.panel
        if panel.events.qsize() >= 5 or panel.state["message"] == "촬영 중":
            return self.send_error(409)
        panel.events.put("voice_" + cmd if cmd in {"next", "prev", "reset", "repeat"} else cmd)
        self.reply(b"{}", "application/json")
