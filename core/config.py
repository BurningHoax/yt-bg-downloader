import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DOWNLOAD_DIR = BASE_DIR / "downloads"
COOKIE_DIR = BASE_DIR / "cookies"
CONFIG_FILE = BASE_DIR / "config.json"

# This to Ensure runtime directories exist safely, hope so...
DOWNLOAD_DIR.mkdir(exist_ok=True)
COOKIE_DIR.mkdir(exist_ok=True)

ALLOWED_BROWSERS = {"auto", "firefox", "chrome", "edge", "brave", "safari", "none"}
ALLOWED_FORMATS = {"mp4", "mkv", "webm"}

DEFAULT_CONFIG = {
    "host": "127.0.0.1",
    "port": 8765,
    "preferred_browser": "auto",
    "merge_format": "mp4",
    "max_concurrent_jobs": 2,
    "rate_limit": ""  # Optional, for like "5M" to cap download speed
}

def load_config() -> dict:
    if not CONFIG_FILE.exists():
        CONFIG_FILE.write_text(json.dumps(DEFAULT_CONFIG, indent=2), encoding="utf-8")
        return DEFAULT_CONFIG.copy()

    try:
        user_cfg = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return DEFAULT_CONFIG.copy()

    cfg = DEFAULT_CONFIG.copy()
    cfg.update(user_cfg)

    if cfg["preferred_browser"] not in ALLOWED_BROWSERS:
        cfg["preferred_browser"] = "auto"

    if cfg["merge_format"] not in ALLOWED_FORMATS:
        cfg["merge_format"] = "mp4"

    # Lil Security to Always lock to localhost loopback
    cfg["host"] = "127.0.0.1"

    # This block for Stability - Clamp concurrent downloads between 1 and 4
    try:
        jobs = int(cfg.get("max_concurrent_jobs", 2))
    except (ValueError, TypeError):
        jobs = 2
    cfg["max_concurrent_jobs"] = max(1, min(jobs, 4))

    return cfg