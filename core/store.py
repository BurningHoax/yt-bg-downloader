import threading
import uuid

from core.config import FORMATS
from core.utils import check_url, clean_name, delete_partials

ALLOWED_FORMATS = FORMATS | {"mp3"}
STOPPED = {"paused", "cancelled"}
FINISHED = {"done", "error", "cancelled"}

jobs = {}
procs = {}
lock = threading.Lock()


def create_job(raw_url, cfg, raw_name="", raw_fmt=""):
    url = check_url(raw_url)
    name = clean_name(raw_name)
    fmt = raw_fmt.strip().lower()
    if fmt not in ALLOWED_FORMATS:
        fmt = cfg["format"]

    job = {
        "id": uuid.uuid4().hex[:8],
        "url": url,
        "filename": name,
        "format": fmt,
        "status": "queued",
        "progress": 0,
        "log": "Waiting...",
    }
    with lock:
        jobs[job["id"]] = job
    return job


def get_job(job_id):
    with lock:
        return dict(jobs[job_id]) if job_id in jobs else None


def update_job(job_id, **fields):
    with lock:
        if job_id in jobs:
            jobs[job_id].update(fields)


def is_stopped(job_id):
    with lock:
        job = jobs.get(job_id)
        return not job or job["status"] in STOPPED


def list_jobs():
    with lock:
        return list(reversed(list(jobs.values())))


def set_proc(job_id, proc):
    with lock:
        if proc:
            procs[job_id] = proc
        else:
            procs.pop(job_id, None)


def _kill_proc(job_id, wait=False):
    with lock:
        proc = procs.get(job_id)
    if not proc:
        return
    proc.terminate()
    if wait:
        try:
            proc.wait(timeout=3)
        except Exception:
            proc.kill()


def pause_job(job_id):
    with lock:
        job = jobs.get(job_id)
        if not job or job["status"] not in {"running", "queued"}:
            return False
        job.update(status="paused", log="Paused.")
    _kill_proc(job_id)
    return True


def cancel_job(job_id):
    with lock:
        job = jobs.get(job_id)
        if not job or job["status"] not in {"running", "queued", "paused"}:
            return False
        job.update(status="cancelled", log="Cancelled.")
        prefix = job["filename"]
    _kill_proc(job_id, wait=True)
    delete_partials(prefix)
    return True


def resume_job(job_id):
    with lock:
        job = jobs.get(job_id)
        if not job or job["status"] != "paused":
            return False
        job.update(status="queued", log="Resuming...")
    return True


def dismiss_job(job_id):
    with lock:
        job = jobs.get(job_id)
        if job and job["status"] in FINISHED:
            del jobs[job_id]
            return True
    return False


def clear_finished():
    with lock:
        done_ids = [jid for jid, j in jobs.items() if j["status"] in FINISHED]
        for jid in done_ids:
            del jobs[jid]