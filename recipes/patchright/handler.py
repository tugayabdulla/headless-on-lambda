"""Open a page with Patchright on AWS Lambda and return its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import os
import time

from patchright.sync_api import sync_playwright


def fetch_title(url: str) -> tuple[str, str]:
    # Patchright's Node.js driver exits without a home directory, and Lambda
    # leaves HOME unset; /tmp is the only writable place.
    os.environ.setdefault("HOME", "/tmp")
    with sync_playwright() as p:
        # Patchright already turns Chrome's sandbox off. The zygote's renderer
        # processes crash on Lambda.
        browser = p.chromium.launch(args=["--no-zygote"])
        try:
            page = browser.new_page()
            page.goto(url)
            return page.title(), f"Chromium {browser.version}"
        finally:
            browser.close()


def handler(event, context):
    started = time.monotonic()
    title, browser = fetch_title(event.get("url", "https://example.com"))
    # Patchright pins its own browser build, so the handler reports it.
    return {"title": title, "seconds": round(time.monotonic() - started, 2), "browser": browser}
