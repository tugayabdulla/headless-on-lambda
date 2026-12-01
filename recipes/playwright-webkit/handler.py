"""Open a page with Playwright and WebKit on AWS Lambda and return its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import os
import time

from playwright.sync_api import sync_playwright


def fetch_title(url: str) -> tuple[str, str]:
    # Playwright's Node.js driver exits without a home directory, and Lambda
    # leaves HOME unset; /tmp is the only writable place.
    os.environ.setdefault("HOME", "/tmp")
    with sync_playwright() as p:
        browser = p.webkit.launch()
        try:
            page = browser.new_page()
            page.goto(url)
            return page.title(), f"WebKit {browser.version}"
        finally:
            browser.close()


def handler(event, context):
    started = time.monotonic()
    title, browser = fetch_title(event.get("url", "https://example.com"))
    # Playwright pins its own browser build, so the handler reports it.
    return {"title": title, "seconds": round(time.monotonic() - started, 2), "browser": browser}
