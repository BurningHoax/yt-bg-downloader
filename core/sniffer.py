import html
import re
import time
from urllib.parse import urljoin

STREAM_RE = re.compile(r"https?://[^\s\"'<>\\]+?\.(?:m3u8|mpd|mp4)(?:\?[^\s\"'<>\\]*)?", re.I)


def sniff_stream(page_url: str, max_seconds: float = 15.0) -> str | None:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None

    found: str | None = None
    deadline = time.monotonic() + max_seconds

    def catch_url(url: str):
        nonlocal found
        if not found and (".m3u8" in url.lower() or ".mpd" in url.lower()):
            found = url

    def scan_dom(page) -> str | None:
        for frame in page.frames:
            try:
                # 1. Direct <video> / <source> inside frame
                src = frame.evaluate(
                    """() => {
                        const s = document.querySelector('video source[src], video[src]');
                        return s ? (s.getAttribute('src') || s.src) : null;
                    }"""
                )
                if src:
                    base = frame.url if frame.url.startswith("http") else page_url
                    return urljoin(base, src)

                # 2. Check <iframe srcdoc="..."> attributes directly (instant, bypasses sandbox delays)
                srcdocs = frame.evaluate(
                    """() => Array.from(document.querySelectorAll('iframe[srcdoc]'))
                                     .map(f => f.getAttribute('srcdoc') || '')"""
                )
                for raw_doc in srcdocs:
                    unescaped = html.unescape(raw_doc)
                    m = STREAM_RE.search(unescaped)
                    if m:
                        return urljoin(page_url, m.group(0))

                # 3. Regex over frame HTML
                m = STREAM_RE.search(frame.content())
                if m:
                    return urljoin(page_url, m.group(0))
            except Exception:
                continue
        return None

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=["--disable-blink-features=AutomationControlled", "--no-sandbox"],
            )
            try:
                context = browser.new_context(
                    user_agent=(
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/131.0.0.0 Safari/537.36"
                    )
                )
                page = context.new_page()
                page.set_default_timeout(5000)

                # Block heavy images/fonts/stylesheets so page loads in <2s
                page.route(
                    "**/*",
                    lambda route: route.abort()
                    if route.request.resource_type in ("image", "font", "stylesheet")
                    else route.continue_(),
                )
                page.on("request", lambda req: catch_url(req.url))
                page.on("response", lambda res: catch_url(res.url))

                try:
                    page.goto(page_url, wait_until="commit", timeout=10000)
                except Exception:
                    pass

                while time.monotonic() < deadline and not found:
                    direct = scan_dom(page)
                    if direct:
                        found = direct
                        break

                    for frame in page.frames:
                        for sel in (".wps-iframe-loader", ".wps-player", "video", "[class*='play']"):
                            try:
                                el = frame.query_selector(sel)
                                if el:
                                    el.click(timeout=500, force=True)
                            except Exception:
                                pass

                    page.wait_for_timeout(800)
            finally:
                try:
                    browser.close()
                except Exception:
                    pass
    except Exception:
        return None

    return found