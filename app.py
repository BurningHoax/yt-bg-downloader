import json
import os
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from core.branding import APP_NAME, BANNER, HANDLE, info
from core.config import DOWNLOADS, ROOT, load_config
from core.engine import add_job, clear_finished, list_jobs, remove_job

cfg = load_config()
gate = threading.Semaphore(cfg["max_jobs"])
static_dir = ROOT / "static"

STATIC_FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "application/javascript; charset=utf-8"),
}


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
        if self.path in STATIC_FILES:
            filename, mime = STATIC_FILES[self.path]
            target = static_dir / filename
            if not target.exists():
                self.send_json({"error": f"Missing {filename}"}, 404)
                return
            self.send_headers(mime)
            self.wfile.write(target.read_bytes())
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

        elif self.path == "/api/dismiss":
            size = int(self.headers.get("Content-Length", 0))
            if size <= 0 or size > 1024:
                self.send_json({"error": "Invalid request."}, 400)
                return

            try:
                body = json.loads(self.rfile.read(size).decode("utf-8"))
                job_id = str(body.get("id", "")).strip()
                if job_id == "all":
                    clear_finished()
                else:
                    remove_job(job_id)
                self.send_json({"ok": True})
            except json.JSONDecodeError:
                self.send_json({"error": "Invalid JSON."}, 400)
        else:
            self.send_json({"error": "Not found"}, 404)


if __name__ == "__main__":
    print(BANNER)
    try:
        server = ThreadingHTTPServer((cfg["host"], cfg["port"]), AppHandler)
    except OSError:
        print(f"Already running at http://{cfg['host']}:{cfg['port']}")
        raise SystemExit(0)

    print(f"Running at http://{cfg['host']}:{cfg['port']}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()