"""Open a page with SeleniumBase and Firefox on AWS Lambda and return its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import os
import time

from seleniumbase import Driver


def fetch_title(url: str) -> str:
    # Firefox exits at start without a home directory, and Lambda leaves HOME
    # unset; /tmp is the only writable place.
    os.environ.setdefault("HOME", "/tmp")
    # SeleniumBase creates a downloaded_files folder in the working directory,
    # and /var/task is read-only on Lambda.
    os.chdir("/tmp")
    # UC Mode is Chrome only, so this is SeleniumBase's regular mode. On Linux,
    # headless=True expects a virtual display (Xvfb), which Lambda does not
    # have, so -headless is passed to Firefox directly.
    driver = Driver(browser="firefox", firefox_arg="-headless")
    try:
        driver.get(url)
        return driver.title
    finally:
        driver.quit()


def handler(event, context):
    started = time.monotonic()
    title = fetch_title(event.get("url", "https://example.com"))
    return {"title": title, "seconds": round(time.monotonic() - started, 2)}
