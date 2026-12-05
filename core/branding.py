APP_NAME = "yt-bg-downloader"
VERSION = "1.0.0"
AUTHOR = "Nishant Kumar"
HANDLE = "BurningHoax"
REPO = "https://github.com/BurningHoax/yt-bg-downloader"

BANNER = f"""
{APP_NAME} v{VERSION}
Built by {AUTHOR} (@{HANDLE})
{REPO}
"""

def info():
    return {
        "app": APP_NAME,
        "version": VERSION,
        "author": AUTHOR,
        "handle": HANDLE,
        "repo": REPO,
    }