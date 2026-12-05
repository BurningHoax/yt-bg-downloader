import os
import shutil
import subprocess
import sys

from core.branding import BANNER


def check_tools():
    print(BANNER)
    missing = [tool for tool in ("yt-dlp", "ffmpeg") if not shutil.which(tool)]

    if not missing:
        print("All required tools (yt-dlp, ffmpeg) are installed and ready.")
        return

    print(f"Missing tools: {', '.join(missing)}")

    if os.name == "nt" and shutil.which("winget"):
        ans = input("Install missing tools using winget now? (y/n): ").strip().lower()
        if ans == "y":
            if "yt-dlp" in missing:
                subprocess.run(["winget", "install", "-e", "--id", "yt-dlp.yt-dlp"])
            if "ffmpeg" in missing:
                subprocess.run(["winget", "install", "-e", "--id", "Gyan.FFmpeg"])
            print("\nDone. Restart your terminal so PATH updates take effect.")
            return

    elif sys.platform == "darwin" and shutil.which("brew"):
        ans = input("Install missing tools using Homebrew now? (y/n): ").strip().lower()
        if ans == "y":
            subprocess.run(["brew", "install", *missing])
            return

    print("\nInstall them manually before running:")
    print("  Windows: winget install yt-dlp.yt-dlp Gyan.FFmpeg")
    print("  macOS:   brew install yt-dlp ffmpeg")
    print("  Linux:   sudo apt install ffmpeg && python3 -m pip install -U yt-dlp")


if __name__ == "__main__":
    check_tools()