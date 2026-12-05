# yt-bg-downloader

A lightweight background video downloader powered by `yt-dlp`. Paste a link in your browser, close the tab if you want, and let it download and merge quietly in the background.

Built by **Nishant Kumar (@BurningHoax)**.

---

## What You Need First
* **Python 3.10 or newer** installed on your PC/Mac (make sure **"Add Python to PATH"** was checked during Windows installation).
* **yt-dlp** and **ffmpeg** (needed to merge high-res video and audio into a single `.mp4` file—our setup script can install both for you).

---

## Folder Structure
```text
yt-bg-downloader/
├── core/               # Config, branding, and download engine
├── static/             # Browser UI (HTML, CSS, JS)
├── downloads/          # Your saved videos land here (created automatically)
├── cookies/            # Drop cookies.txt here if auto-login fails (created automatically)
├── app.py              # Local web server
├── setup_check.py      # Checks/installs yt-dlp and ffmpeg
├── start_windows.vbs   # Silent background launcher for Windows
└── start_unix.sh       # Silent background launcher for Mac/Linux
```

---

## How to Set It Up

### 1. Get the code
Open your terminal / Command Prompt and run:
```bash
git clone https://github.com/BurningHoax/yt-bg-downloader.git
cd yt-bg-downloader
```
*(Or click **Code → Download ZIP** on GitHub, extract the folder, and open a terminal inside it.)*

### 2. Check and install dependencies
Run the setup helper:
```bash
python setup_check.py
```
*(On Mac or Linux, use `python3 setup_check.py`.)*

If `yt-dlp` or `ffmpeg` is missing, it will offer to install them automatically using `winget` (Windows) or `brew` (Mac). **Restart your terminal** once that finishes so your system PATH updates.
### 3. Start it in the background

* **Windows:**
  Double-click **`start_windows.vbs`**. It starts the downloader silently in the background and automatically opens the UI in your browser.
  * *Want it to start automatically when Windows boots?* Right-click `start_windows.vbs` → **Create shortcut**, press `Win + R`, type `shell:startup`, press Enter, and move the shortcut inside.

* **Mac / Linux:**
  ```bash
  chmod +x start_unix.sh
  ./start_unix.sh
  ```

*(Want to see terminal logs for debugging? Run `python app.py` directly instead of the background launcher.)*

### 4. Download videos
1. Your browser will automatically open **`[http://127.0.0.1:8765](http://127.0.0.1:8765)`** (bookmark it in case you close the tab and want to reopen it later).
2. Paste any supported video URL and click **Download** (or press **Enter**).
3. Track live progress in the queue, dismiss finished cards with **×**, or click **Downloads Folder** to open `downloads/` directly.

---

## Login-Only Videos & Cookies
You don't need any setup for normal public links. The tool tries downloading directly first—and only if a site blocks it, it automatically checks your browser sessions in the background.

* **Windows tip:** Chrome and Edge lock their cookie files on Windows, so keep **Firefox** logged into sites that require an account. `auto` mode checks Firefox first.
* **Manual fallback:** If auto-login still fails on a tricky site, export a Netscape-format `cookies.txt` file (using a browser extension like *Get cookies.txt LOCALLY*) and save it as `cookies/cookies.txt`.
* **DRM limit:** Paid DRM-encrypted movies and shows (Netflix, Prime Video, Hotstar catalog titles, etc.) cannot be downloaded.

---

## Settings (`config.json`)
A `config.json` file is created automatically in the main folder on your first run. Open it in any text editor to change defaults:

```json
{
  "host": "127.0.0.1",
  "port": 8765,
  "browser": "auto",
  "format": "mp4",
  "max_jobs": 2,
  "speed_limit": ""
}
```

* **`port`**: Change `8765` if another local app already uses that port.
* **`browser`**: `"auto"`, `"firefox"`, `"chrome"`, `"edge"`, `"brave"`, `"safari"`, or `"none"`.
* **`format`**: Output file type (`"mp4"`, `"mkv"`, or `"webm"`).
* **`max_jobs`**: Maximum simultaneous downloads (`1` to `4`).
* **`speed_limit`**: Cap download speed so it doesn't hog your Wi-Fi (e.g., `"5M"` for 5 MB/s, or `""` for unlimited).

*(Stop and restart the background app after editing `config.json`.)*

---

## Troubleshooting

* **Downloads suddenly start failing on YouTube/social sites:** Sites update their video players frequently. Update `yt-dlp` by running:
  ```bash
  yt-dlp -U
  ```
  *(If a fix hasn't hit the monthly stable release yet, run `yt-dlp --update-to nightly`.)*
* **`http://127.0.0.1:8765` won't load after double-clicking `start_windows.vbs`:** Make sure Python is added to your Windows PATH, or run `python app.py` in PowerShell to see what error message pops up.
* **Video downloads without audio (or saves as two separate files):** `ffmpeg` is missing or not in your PATH. Re-run `python setup_check.py` and restart your terminal.

---

## How to Stop It
* **Windows:** Open PowerShell and run `taskkill /F /IM pythonw.exe` (or open **Task Manager → Details** and end `pythonw.exe`).
* **Mac / Linux:** Run `pkill -f "python3 app.py"`.

---

## License
Apache License 2.0. Built by **Nishant Kumar (@BurningHoax)**—keep the `LICENSE` and `NOTICE` files intact if you share, fork, or modify this project.