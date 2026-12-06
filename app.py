import json
import os
import subprocess
import threading
import webview
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from core.branding import APP_NAME, BANNER, HANDLE, info
from core.config import DOWNLOADS, ROOT, load_config
from core.store import (
    cancel_job,
    clear_finished,
    create_job,
    dismiss_job,
    list_jobs,
    pause_job,
    resume_job,
)
from core.worker import start_worker

cfg = load_config()
gate = threading.Semaphore(cfg["max_jobs"])
static_dir = ROOT / "static"

STATIC = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "application/javascript; charset=utf-8"),
}

ACTIONS = {
    "pause": lambda jid: pause_job(jid),
    "resume": lambda jid: resume_job(jid) and start_worker(jid, cfg, gate),
    "cancel": lambda jid: cancel_job(jid),
    "dismiss": lambda jid: dismiss_job(jid),
    "clear": lambda _: clear_finished(),
}


def open_downloads_folder():
    if os.name == "nt":
        os.startfile(str(DOWNLOADS))
    elif os.uname().sysname == "Darwin":
        subprocess.Popen(["open", str(DOWNLOADS)])
    else:
        subprocess.Popen(["xdg-open", str(DOWNLOADS)])


class AppHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _headers(self, mime, status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("X-Powered-By", f"{APP_NAME} (@{HANDLE})")
        self.end_headers()

    def _json(self, data, status=200):
        self._headers("application/json; charset=utf-8", status)
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def _trusted(self):
        origin = self.headers.get("Origin", "")
        return not origin or urlparse(origin).hostname in {"127.0.0.1", "localhost"}

    def _body(self, limit=8192):
        size = int(self.headers.get("Content-Length", 0))
        if size <= 0 or size > limit:
            raise ValueError("Invalid request size.")
        return json.loads(self.rfile.read(size).decode("utf-8"))

    def do_GET(self):
        if self.path in STATIC:
            name, mime = STATIC[self.path]
            file = static_dir / name
            if not file.exists():
                return self._json({"error": f"Missing {name}"}, 404)
            self._headers(mime)
            self.wfile.write(file.read_bytes())
        elif self.path == "/api/meta":
            self._json(info())
        elif self.path == "/api/jobs":
            self._json({"jobs": list_jobs()})
        else:
            self._json({"error": "Not found"}, 404)

    def do_POST(self):
        if not self._trusted():
            return self._json({"error": "Blocked external request."}, 403)

        try:
            if self.path == "/api/download":
                b = self._body()
                job = create_job(str(b.get("url", "")), cfg, str(b.get("filename", "")), str(b.get("format", "")))
                start_worker(job["id"], cfg, gate)
                self._json({"job": job}, 201)

            elif self.path == "/api/job-action":
                b = self._body(1024)
                fn = ACTIONS.get(str(b.get("action", "")).strip())
                if not fn:
                    return self._json({"error": "Unknown action."}, 400)
                fn(str(b.get("id", "")).strip())
                self._json({"ok": True})

            elif self.path == "/api/open-downloads":
                open_downloads_folder()
                self._json({"ok": True})

            else:
                self._json({"error": "Not found"}, 404)

        except (json.JSONDecodeError, ValueError) as err:
            self._json({"error": str(err)}, 400)

if __name__ == "__main__":
    print(BANNER)
    url = f"http://{cfg['host']}:{cfg['port']}"
    try:
        server = ThreadingHTTPServer((cfg["host"], cfg["port"]), AppHandler)
    except OSError:
        webview.create_window(APP_NAME, url, width=720, height=680, min_size=(540, 520))
        webview.start()
        raise SystemExit(0)

    threading.Thread(target=server.serve_forever, daemon=True).start()
    webview.create_window(APP_NAME, url, width=720, height=680, min_size=(540, 520))
    webview.start()
    server.server_close()