import os
import re
import subprocess
import threading
import uuid
from urllib.parse import urlparse

from core.branding import APP_NAME, AUTHOR_HANDLE
from core.config import COOKIE_DIR, DOWNLOAD_DIR

# Thread-safe in-memory job registry
JOBS: dict[str, dict] = {}
JOBS_LOCK = threading.Lock()

# Only permit standard HTTP/HTTPS web URLs
ALLOWED_SCHEMES = {"http", "https"}
RATE_LIMIT_PATTERN = re.compile(r"^\d+[KMG]?$", re.IGNORECASE)


def validate_url(raw_url: str) -> str:
    """Ensure the input is a valid HTTP/HTTPS URL and cannot be parsed as a CLI flag."""
    url = raw_url.strip()
    if not url:
        raise ValueError("URL cannot be empty.")

    # Security: Block strings starting with '-' so yt-dlp never treats user input as a CLI flag
    if url.startswith("-"):
        raise ValueError("Invalid URL format.")

    parsed = urlparse(url)
    if parsed.scheme.lower() not in ALLOWED_SCHEMES or not parsed.netloc:
        raise ValueError("Only valid http:// or https:// URLs are supported.")

    return url


def build_cookie_attempts(browser_choice: str) -> list[list[str]]:
    """Build an ordered list of authentication fallbacks."""
    # Priority 1: Explicit cookies.txt dropped into ./cookies/
    custom_cookie = COOKIE_DIR / "cookies.txt"
    if custom_cookie.exists() and custom_cookie.is_file():
        return [["--cookies", str(custom_cookie)]]

    if browser_choice == "none":
        return []

    if browser_choice != "auto":
        return [["--cookies-from-browser", browser_choice]]

    # Priority 2: Auto-detect browsers (Firefox first on Windows to avoid DPAPI App-Bound locks)
    browsers = (
        ["firefox", "brave", "edge", "chrome"]
        if os.name == "nt"
        else ["chrome", "firefox", "safari", "brave"]
    )
    return [["--cookies-from-browser", b] for b in browsers]


def _update_job(job_id: str, **fields) -> None:
    with JOBS_LOCK:
        if job_id in JOBS:
            JOBS[job_id].update(fields)


def get_all_jobs() -> list[dict]:
    with JOBS_LOCK:
        # Return newest jobs first
        return list(reversed(list(JOBS.values())))


def _spawn_ytdlp(cmd: list[str]) -> subprocess.Popen:
    creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    return subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=creationflags,
    )


def _worker(job_id: str, url: str, config: dict, semaphore: threading.Semaphore) -> None:
    with semaphore:
        _update_job(job_id, status="running", log="Preparing download...")

        output_template = str(DOWNLOAD_DIR / "%(title,id)s.%(ext)s")
        merge_fmt = config.get("merge_format", "mp4")
        rate_limit = str(config.get("rate_limit", "")).strip()

        base_cmd = [
            "yt-dlp",
            "--newline",
            "--no-playlist",
            "-f", "bv*+ba/b",
            "--merge-output-format", merge_fmt,
            "--add-metadata",
            "--postprocessor-args",
            f"ffmpeg:-metadata comment='Downloaded via {APP_NAME} by @{AUTHOR_HANDLE}'",
            "-o", output_template,
        ]

        if rate_limit and RATE_LIMIT_PATTERN.match(rate_limit):
            base_cmd.extend(["-r", rate_limit])

        attempts = [[]] + build_cookie_attempts(config.get("preferred_browser", "auto"))

        for idx, auth_args in enumerate(attempts, start=1):
            mode_label = "direct (no cookies)" if not auth_args else " ".join(auth_args)
            _update_job(job_id, log=f"Attempt {idx}/{len(attempts)}: {mode_label}...")

            # Security: '--' ends option parsing so URL is strictly positional
            full_cmd = base_cmd + auth_args + ["--", url]

            try:
                proc = _spawn_ytdlp(full_cmd)
            except FileNotFoundError:
                _update_job(
                    job_id,
                    status="error",
                    log="Error: yt-dlp binary not found in PATH.",
                )
                return

            recent_lines: list[str] = []
            assert proc.stdout is not None
            for line in proc.stdout:
                clean = line.strip()
                if clean:
                    recent_lines.append(clean)
                    _update_job(
                        job_id,
                        log=f"[{mode_label}]\n" + "\n".join(recent_lines[-6:]),
                    )

            proc.wait()
            if proc.returncode == 0:
                _update_job(
                    job_id,
                    status="done",
                    log=f"Completed via {mode_label}.\nSaved to downloads/ folder.",
                )
                return

            combined = "\n".join(recent_lines).lower()
            if "drm" in combined or "widevine" in combined:
                _update_job(
                    job_id,
                    status="error",
                    log="Blocked: This stream uses DRM protection, which yt-dlp cannot download.",
                )
                return

        _update_job(
            job_id,
            status="error",
            log="All download attempts failed. Make sure you are logged into the site in Firefox or place cookies.txt in cookies/.",
        )


def enqueue_download(raw_url: str, config: dict, semaphore: threading.Semaphore) -> dict:
    clean_url = validate_url(raw_url)
    job_id = str(uuid.uuid4())[:8]

    job_entry = {
        "id": job_id,
        "url": clean_url,
        "status": "queued",
        "log": "Waiting in queue...",
    }

    with JOBS_LOCK:
        JOBS[job_id] = job_entry

    thread = threading.Thread(
        target=_worker,
        args=(job_id, clean_url, config, semaphore),
        daemon=True,
    )
    thread.start()
    return job_entry