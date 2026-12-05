import json
import os
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from core.branding import APP_NAME, BANNER, HANDLE, info
from core.config import DOWNLOADS, ROOT, load_config
from core.engine import add_job, list_jobs

cfg = load_config()
gate = threading.Semaphore(cfg["max_jobs"])
ui_file = ROOT / "static" / "index.html"


class AppHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_headers(self, content_type, status=200):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("X-Powered-By", f"{APP_NAME} (@{HANDLE})")
        self.end_headers()

    def send_json(self, data, status=200):
        self.send_headers("application/json; charset=utf-8", status)
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def allowed_origin(self):
        origin = self.headers.get("Origin", "")
        if not origin:
            return True
        return urlparse(origin).hostname in {"127.0.0.1", "localhost"}

    def do_GET(self):
        if self.path == "/":
            if not ui_file.exists():
                self.send_json({"status": "Server running. Add static/index.html next."})
                return
            self.send_headers("text/html; charset=utf-8")
            self.wfile.write(ui_file.read_bytes())
        elif self.path == "/api/meta":
            self.send_json(info())
        elif self.path == "/api/jobs":
            self.send_json({"jobs": list_jobs()})
        else:
            self.send_json({"error": "Not found"}, 404)

    def do_POST(self):
        if not self.allowed_origin():
            self.send_json({"error": "Blocked external request."}, 403)
            return

        if self.path == "/api/download":
            size = int(self.headers.get("Content-Length", 0))
            if size <= 0 or size > 8192:
                self.send_json({"error": "Invalid request size."}, 400)
                return

            try:
                body = json.loads(self.rfile.read(size).decode("utf-8"))
                job = add_job(str(body.get("url", "")), cfg, gate)
                self.send_json({"job": job}, 201)
            except (json.JSONDecodeError, ValueError) as err:
                self.send_json({"error": str(err)}, 400)

        elif self.path == "/api/open-downloads":
            if os.name == "nt":
                os.startfile(str(DOWNLOADS))
            elif os.uname().sysname == "Darwin":
                subprocess.Popen(["open", str(DOWNLOADS)])
            else:
                subprocess.Popen(["xdg-open", str(DOWNLOADS)])
            self.send_json({"ok": True})

        else:
            self.send_json({"error": "Not found"}, 404)


if __name__ == "__main__":
    print(BANNER)
    print(f"Running at http://{cfg['host']}:{cfg['port']}")
    server = ThreadingHTTPServer((cfg["host"], cfg["port"]), AppHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()