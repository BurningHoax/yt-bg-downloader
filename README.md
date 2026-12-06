# yt-bg-downloader

A lightweight, local desktop video downloader powered by `yt-dlp` and `ffmpeg` with a native desktop window, multi-threaded background queue, pause/resume/cancel controls, and automatic JS stream detection.

---

## Features
- **Standalone Desktop Window:** Launches in its own native window via `pywebview` (no browser tabs or address bar).
- **Multi-Threaded Background Queue:** Run multiple downloads concurrently with live progress bars and status logs.
- **Full Download Controls:** Pause, resume, and cancel active downloads cleanly with automatic `.part` cleanup on cancel.
- **Custom Filenames & Formats:** Set custom output filenames and choose between `MP4`, `MKV`, `WEBM`, or `MP3` (audio-only).
- **Automatic Cookie & Stream Fallback:** Tries browser cookies automatically and falls back to headless Playwright stream sniffing for JS-rendered `<video>` and `.m3u8` embeds.

---

## Option 1: Easy Install (Windows `.exe` Installer)
No Python, `yt-dlp`, or `ffmpeg` setup required.

1. Download **`yt-bg-downloader-setup.exe`** from the [Releases](https://github.com/BurningHoax/yt-bg-downloader/releases) page.
2. Run the installer *(if Windows SmartScreen appears, click **More info → Run anyway**)*.
3. Launch **yt-bg-downloader** from your Start Menu or Desktop shortcut.

---

## Option 2: Run From Source (Developers)

### Prerequisites
- **Python 3.11+**
- **`yt-dlp`** and **`ffmpeg`** installed and available in your system `PATH`

### Setup & Launch
1. Clone the repository:
   ```bash
   git clone [https://github.com/BurningHoax/yt-bg-downloader.git](https://github.com/BurningHoax/yt-bg-downloader.git)
   cd yt-bg-downloader
   ```
2. Install Python dependencies:
   ```bash
   pip install pywebview
   ```
   *(Optional, for JS-rendered `.m3u8` stream detection)*:
   ```bash
   pip install playwright
   playwright install chromium
   ```
3. Run the app:
   ```bash
   python app.py
   ```

---

## Project Structure
```text
yt-bg-downloader/
├── core/
│   ├── branding.py      # App metadata and signature
│   ├── config.py        # Paths, defaults, and settings loader
│   ├── utils.py         # URL/filename sanitization, cookie lookup, temp cleanup
│   ├── store.py         # Thread-safe job state and process controls
│   ├── sniffer.py       # Headless Chromium DOM/.m3u8 fallback
│   └── worker.py        # yt-dlp execution loop
├── static/
│   ├── index.html       # Desktop UI markup
│   ├── style.css        # Dark theme styles
│   └── app.js           # Queue polling and control actions
├── app.py               # Local HTTP server and pywebview window entry point
├── installer.iss        # Inno Setup script for Windows installer
└── version_info.txt     # Windows executable version and copyright metadata
```

---

## Building the Windows Installer Yourself
1. Place **`yt-dlp.exe`** and **`ffmpeg.exe`** inside a local `bin/` folder (ignored by Git).
2. Bundle the application using PyInstaller:
   ```powershell
   pip install pyinstaller
   pyinstaller --noconfirm --onedir --windowed --contents-directory "." `
     --name "yt-bg-downloader" `
     --icon "icon.ico" `
     --version-file "version_info.txt" `
     --add-data "static;static" `
     --add-binary "bin/yt-dlp.exe;." `
     --add-binary "bin/ffmpeg.exe;." `
     app.py
   ```
3. Open `installer.iss` in **Inno Setup Compiler** and press `Ctrl + F9` to generate `release/yt-bg-downloader-setup.exe`.

---

## Configuration
On first launch, a `config.json` file is created automatically in the app directory:

| Key | Default | Description |
| :--- | :--- | :--- |
| `host` | `"127.0.0.1"` | Local server bind address |
| `port` | `8765` | Local server port |
| `max_jobs` | `3` | Maximum simultaneous downloads |
| `format` | `"mp4"` | Default output container (`mp4`, `mkv`, `webm`) |
| `browser` | `"auto"` | Browser cookie source (`auto`, `firefox`, `chrome`, `edge`, `brave`, `none`) |
| `speed_limit` | `""` | Optional bandwidth cap (e.g., `"2M"`, `"500K"`) |

---

## Legal Notice
This tool is intended strictly for downloading content you own, have permission to download, or that is available under an open license. Respect copyright laws and the terms of service of supported platforms.

---

Built with ❤️ by **Nishant Kumar** ([@BurningHoax](https://github.com/BurningHoax))