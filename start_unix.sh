#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
nohup python3 app.py >/dev/null 2>&1 &
echo "yt-bg-downloader running in background at http://127.0.0.1:8765"