"""Open a page with Playwright and Chrome for Testing on AWS Lambda and return
its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import os
import time

from playwright.sync_api import sync_playwright

CHROME = "/opt/chrome-linux64/chrome"


def fetch_title(url: str) -> tuple[str, str]:
    # Playwright's Node.js driver exits without a home directory, and Lambda
    # leaves HOME unset; /tmp is the only writable place.
    os.environ.setdefault("HOME", "/tmp")
    with sync_playwright() as p:
        # The pinned Chrome for Testing instead of Playwright's own Chromium.
        # Playwright already turns Chrome's sandbox off. The zygote's renderer
        # processes crash on Lambda.
        browser = p.chromium.launch(executable_path=CHROME, args=["--no-zygote"])
        try:
            page = browser.new_page()
            page.goto(url)
            return page.title(), f"Chrome {browser.version}"
        finally:
            browser.close()


def handler(event, context):
    started = time.monotonic()
    title, browser = fetch_title(event.get("url", "https://example.com"))
    return {"title": title, "seconds": round(time.monotonic() - started, 2), "browser": browser}
