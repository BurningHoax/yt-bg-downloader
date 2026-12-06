from urllib.parse import urljoin


def sniff_stream(page_url):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None

    found = None
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"
        )
        page.on("request", lambda r: None if found else globals().update() or None)

        def catch(req):
            nonlocal found
            if not found and (".m3u8" in req.url or ".mpd" in req.url):
                found = req.url

        page.on("request", catch)
        try:
            page.goto(page_url, wait_until="domcontentloaded", timeout=20000)
            page.wait_for_selector("video source, video[src]", timeout=8000)
            src = page.eval_on_selector("video source, video[src]", "el => el.getAttribute('src') || el.src")
            if src:
                found = urljoin(page_url, src)
        except Exception:
            pass
        finally:
            browser.close()

    return found