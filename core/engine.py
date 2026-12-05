import os
import re
import subprocess
import threading
import uuid
from urllib.parse import urlparse

from core.branding import APP_NAME, HANDLE
from core.config import COOKIES, DOWNLOADS

jobs = {}
lock = threading.Lock()
speed_pattern = re.compile(r"^\d+[KMG]?$", re.IGNORECASE)
percent_pattern = re.compile(r"\[download\]\s+(\d+(?:\.\d+)?)%")


def check_url(raw):
    url = raw.strip()
    if not url or url.startswith("-"):
        raise ValueError("Invalid link.")

    parsed = urlparse(url)
    if parsed.scheme.lower() not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Only http or https links work.")

    return url


def cookie_steps(browser):
    cookie_file = COOKIES / "cookies.txt"
    if cookie_file.is_file():
        return [["--cookies", str(cookie_file)]]

    if browser == "none":
        return []
    if browser != "auto":
        return [["--cookies-from-browser", browser]]

    order = ["firefox", "brave", "edge", "chrome"] if os.name == "nt" else ["chrome", "firefox", "safari", "brave"]
    return [["--cookies-from-browser", name] for name in order]


def set_job(job_id, **fields):
    with lock:
        if job_id in jobs:
            jobs[job_id].update(fields)


def list_jobs():
    with lock:
        return list(reversed(list(jobs.values())))

def remove_job(job_id):
    with lock:
        job = jobs.get(job_id)
        if not job:
            return False
        if job["status"] in {"done", "error"}:
            del jobs[job_id]
            return True
        return False


def clear_finished():
    with lock:
        finished = [jid for jid, job in jobs.items() if job["status"] in {"done", "error"}]
        for jid in finished:
            del jobs[jid]
        return len(finished)

def start_process(cmd):
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    return subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=flags,
    )


def download_worker(job_id, url, cfg, gate):
    with gate:
        set_job(job_id, status="running", progress=0, log="Starting...")

        cmd = [
            "yt-dlp",
            "--newline",
            "--no-playlist",
            "-f", "bv*+ba/b",
            "--merge-output-format", cfg["format"],
            "--add-metadata",
            "--postprocessor-args", f"ffmpeg:-metadata comment='Downloaded via {APP_NAME} by @{HANDLE}'",
            "-o", str(DOWNLOADS / "%(title,id)s.%(ext)s"),
        ]

        speed = str(cfg.get("speed_limit", "")).strip()
        if speed and speed_pattern.match(speed):
            cmd.extend(["-r", speed])

        attempts = [[]] + cookie_steps(cfg["browser"])

        for step, auth in enumerate(attempts, 1):
            label = "no cookies" if not auth else auth[-1]
            set_job(job_id, progress=0, log=f"Try {step}/{len(attempts)}: {label}...")

            try:
                proc = start_process(cmd + auth + ["--", url])
            except FileNotFoundError:
                set_job(job_id, status="error", log="yt-dlp is not installed or missing from PATH.")
                return

            lines = []
            current_pct = 0
            for line in proc.stdout:
                text = line.strip()
                if not text:
                    continue
                lines.append(text)
                match = percent_pattern.search(text)
                if match:
                    current_pct = min(100, int(float(match.group(1))))
                set_job(job_id, progress=current_pct, log=f"[{label}] {lines[-1]}")

            proc.wait()
            if proc.returncode == 0:
                set_job(job_id, status="done", progress=100, log=f"Saved in downloads/ ({label})")
                return

            output = "\n".join(lines).lower()
            if "drm" in output or "widevine" in output:
                set_job(job_id, status="error", log="DRM protected video. Cannot download.")
                return

        set_job(job_id, status="error", log="Failed. Log in via Firefox or add cookies.txt to cookies/.")


def add_job(raw_url, cfg, gate):
    url = check_url(raw_url)
    job_id = uuid.uuid4().hex[:8]
    job = {"id": job_id, "url": url, "status": "queued", "progress": 0, "log": "Waiting..."}

    with lock:
        jobs[job_id] = job

    threading.Thread(target=download_worker, args=(job_id, url, cfg, gate), daemon=True).start()
    return job