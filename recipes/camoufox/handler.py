"""Open a page with Camoufox on AWS Lambda and return its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import os
import time

# Playwright's Node.js driver and Firefox exit without a home directory, and
# Lambda leaves HOME unset; /tmp is the only writable place.
os.environ.setdefault("HOME", "/tmp")

from camoufox.sync_api import Camoufox  # noqa: E402


def fetch_title(url: str) -> tuple[str, str]:
    # The browser comes from CAMOUFOX_EXECUTABLE_PATH, fetched at build time.
    with Camoufox(headless=True) as browser:
        page = browser.new_page()
        page.goto(url)
        # Camoufox is a Firefox build: reported in the Firefox column.
        return page.title(), f"Firefox (Camoufox {browser.version})"


def handler(event, context):
    started = time.monotonic()
    title, browser = fetch_title(event.get("url", "https://example.com"))
    return {"title": title, "seconds": round(time.monotonic() - started, 2), "browser": browser}
