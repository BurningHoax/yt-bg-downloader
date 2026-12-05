#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
nohup python3 app.py >/dev/null 2>&1 &
sleep 1

if command -v open >/dev/null 2>&1; then
  open "http://127.0.0.1:8765"
elif command -v xdg-open >/dev/null 2>&1; then
  xdg-open "http://127.0.0.1:8765"
fi