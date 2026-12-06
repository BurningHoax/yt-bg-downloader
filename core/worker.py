import os
import subprocess
import threading

from core.branding import APP_NAME, HANDLE
from core.config import DOWNLOADS
from core.sniffer import sniff_stream
from core.store import get_job, is_stopped, set_proc, update_job
from core.utils import cookie_steps, parse_percent, valid_speed


def _base_cmd(job, cfg):
    out = f"{job['filename']}.%(ext)s" if job["filename"] else "%(title,id)s.%(ext)s"
    cmd = [
        "yt-dlp", "--newline", "--continue", "--no-playlist", "--add-metadata",
        "--postprocessor-args", f"ffmpeg:-metadata comment='Downloaded via {APP_NAME} by @{HANDLE}'",
        "-o", str(DOWNLOADS / out),
    ]
    if job["format"] == "mp3":
        cmd.extend(["-f", "bestaudio/best", "-x", "--audio-format", "mp3"])
    else:
        cmd.extend(["-f", "bv*+ba/b", "--merge-output-format", job["format"]])

    speed = valid_speed(cfg.get("speed_limit"))
    if speed:
        cmd.extend(["-r", speed])
    return cmd


def _run_ytdlp(job_id, cmd, url, auth, label, extra=None):
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    proc = subprocess.Popen(
        cmd + auth + (extra or []) + ["--", url],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace", creationflags=flags,
    )
    set_proc(job_id, proc)

    lines, pct = [], 0
    try:
        for raw in proc.stdout:
            if is_stopped(job_id):
                break
            line = raw.strip()
            if not line:
                continue
            lines.append(line)
            new_pct = parse_percent(line)
            if new_pct is not None:
                pct = new_pct
            update_job(job_id, progress=pct, log=f"[{label}] {line}")
        proc.wait()
    finally:
        set_proc(job_id, None)

    return proc.returncode == 0, "\n".join(lines).lower()


def _check_abort(out):
    return "drm" in out or "widevine" in out


def _work(job_id, cfg, gate):
    if is_stopped(job_id):
        return

    with gate:
        job = get_job(job_id)
        if not job or is_stopped(job_id):
            return

        update_job(job_id, status="running", log="Starting...")
        cmd = _base_cmd(job, cfg)

        # 1. Direct attempt without cookies
        update_job(job_id, log="Try 1: direct extraction (no cookies)...")
        try:
            ok, out = _run_ytdlp(job_id, cmd, job["url"], [], "no cookies")
        except FileNotFoundError:
            update_job(job_id, status="error", log="yt-dlp is missing from PATH.")
            return

        if is_stopped(job_id):
            return
        if ok:
            update_job(job_id, status="done", progress=100, log=f"Saved in downloads/ ({job['format'].upper()})")
            return
        if _check_abort(out):
            update_job(job_id, status="error", log="DRM protected video. Cannot download.")
            return

        # 2. DOM / srcdoc stream sniffing before cookie retries
        update_job(job_id, log="Scanning page DOM for hidden stream...")
        stream = sniff_stream(job["url"])
        if is_stopped(job_id):
            return
        if stream:
            update_job(job_id, log="Stream found. Downloading via yt-dlp...")
            ok, out = _run_ytdlp(job_id, cmd, stream, [], "dom-sniffer", ["--referer", job["url"]])
            if is_stopped(job_id):
                return
            if ok:
                update_job(job_id, status="done", progress=100, log=f"Saved in downloads/ ({job['format'].upper()})")
                return
            if _check_abort(out):
                update_job(job_id, status="error", log="DRM protected video. Cannot download.")
                return

        # 3. Fallback to browser cookies if still blocked
        cookies = cookie_steps(cfg["browser"])
        for step, auth in enumerate(cookies, 1):
            if is_stopped(job_id):
                return
            label = auth[-1]
            update_job(job_id, log=f"Cookie retry {step}/{len(cookies)}: {label}...")

            ok, out = _run_ytdlp(job_id, cmd, job["url"], auth, label)
            if is_stopped(job_id):
                return
            if ok:
                update_job(job_id, status="done", progress=100, log=f"Saved in downloads/ ({job['format'].upper()})")
                return
            if _check_abort(out):
                update_job(job_id, status="error", log="DRM protected video. Cannot download.")
                return

        if not is_stopped(job_id):
            update_job(job_id, status="error", log="Failed. Blocked or requires login.")


def start_worker(job_id, cfg, gate):
    threading.Thread(target=_work, args=(job_id, cfg, gate), daemon=True).start()