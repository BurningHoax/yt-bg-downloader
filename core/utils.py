import os
import re
from urllib.parse import urlparse

from core.config import COOKIES, DOWNLOADS

SPEED_RE = re.compile(r"^\d+[KMG]?$", re.IGNORECASE)
PCT_RE = re.compile(r"\[download\]\s+(\d+(?:\.\d+)?)%")


def check_url(raw):
    url = raw.strip()
    if not url or url.startswith("-"):
        raise ValueError("Invalid link.")
    parsed = urlparse(url)
    if parsed.scheme.lower() not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Only http or https links work.")
    return url

def clean_name(raw):
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", raw).strip(" .")
    cleaned = re.sub(r"\.(mp4|mkv|webm|mp3|m4a|mov|avi)$", "", cleaned, flags=re.I)
    return cleaned.strip(" .")[:120]


def valid_speed(raw):
    val = str(raw or "").strip()
    return val if SPEED_RE.match(val) else ""


def parse_percent(line):
    m = PCT_RE.search(line)
    return min(100, int(float(m.group(1)))) if m else None


def cookie_steps(browser):
    cookie_file = COOKIES / "cookies.txt"
    if cookie_file.is_file():
        return [["--cookies", str(cookie_file)]]
    if browser == "none":
        return []
    if browser != "auto":
        return [["--cookies-from-browser", browser]]

    order = ["firefox", "brave", "edge", "chrome"] if os.name == "nt" else ["chrome", "firefox", "safari", "brave"]
    return [["--cookies-from-browser", b] for b in order]


def delete_partials(prefix):
    if not prefix:
        return
    for item in DOWNLOADS.iterdir():
        if item.name.startswith(prefix) and item.suffix in {".part", ".ytdl"}:
            try:
                item.unlink()
            except OSError:
                pass
            