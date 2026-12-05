APP_NAME = "yt-bg-downloader"
APP_VERSION = "1.0.0"
AUTHOR_NAME = "Nishant Kumar"
AUTHOR_HANDLE = "BurningHoax"
REPO_URL = "https://github.com/BurningHoax/yt-bg-downloader"

SIGNATURE_BANNER = f"""
==================================================
  {APP_NAME} v{APP_VERSION}
  Created by {AUTHOR_NAME} (@{AUTHOR_HANDLE})
  Source: {REPO_URL}
==================================================
"""

def get_metadata() -> dict:
    return {
        "app_name": APP_NAME,
        "version": APP_VERSION,
        "author": AUTHOR_NAME,
        "handle": AUTHOR_HANDLE,
        "repo_url": REPO_URL,
    }