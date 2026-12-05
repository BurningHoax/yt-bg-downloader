# yt-bg-downloader

A lightweight local web UI and background wrapper around `yt-dlp` with automatic browser cookie fallback. Paste a link, close the tab, and let it download in the background.

Created by **Nishant Kumar (@BurningHoax)**.

## Features
- **Zero-hassle cookie fallback:** Tries public downloads directly first, then automatically falls back to local browser sessions (`Firefox`, `Brave`, `Edge`, `Chrome`) or an optional `cookies/cookies.txt` file.
- **Silent background mode:** Runs invisibly with no lingering terminal window on Windows, macOS, or Linux.
- **Queue & live progress:** Clean centered interface with real-time progress bars, concurrency limits, and one-click dismissal.
- **Local-first security:** Strictly bound to `127.0.0.1`, blocks cross-origin browser requests, and sanitizes all CLI inputs.

## Quick Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/BurningHoax/yt-bg-downloader.git](https://github.com/BurningHoax/yt-bg-downloader.git)
   cd yt-bg-downloader