import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOWNLOADS = ROOT / "downloads"
COOKIES = ROOT / "cookies"
CONFIG_PATH = ROOT / "config.json"

DOWNLOADS.mkdir(exist_ok=True)
COOKIES.mkdir(exist_ok=True)

BROWSERS = {"auto", "firefox", "chrome", "edge", "brave", "safari", "none"}
FORMATS = {"mp4", "mkv", "webm"}

DEFAULTS = {
    "host": "127.0.0.1",
    "port": 8765,
    "browser": "auto",
    "format": "mp4",
    "max_jobs": 2,
    "speed_limit": "",
}

def load_config():
    if not CONFIG_PATH.exists():
        CONFIG_PATH.write_text(json.dumps(DEFAULTS, indent=2), encoding="utf-8")
        return DEFAULTS.copy()

    try:
        saved = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return DEFAULTS.copy()

    cfg = DEFAULTS.copy()
    cfg.update(saved)

    if cfg["browser"] not in BROWSERS:
        cfg["browser"] = "auto"
    if cfg["format"] not in FORMATS:
        cfg["format"] = "mp4"

    # Keep server local-only and cap active downloads to protect CPU/RAM
    cfg["host"] = "127.0.0.1"
    try:
        limit = int(cfg.get("max_jobs", 2))
    except (ValueError, TypeError):
        limit = 2
    cfg["max_jobs"] = max(1, min(limit, 4))

    return cfg