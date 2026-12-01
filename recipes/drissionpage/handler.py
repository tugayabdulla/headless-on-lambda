"""Open a page with DrissionPage on AWS Lambda and return its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import shutil
import tempfile
import time

from DrissionPage import Chromium, ChromiumOptions
from DrissionPage.common import Settings

CHROME = "/opt/chrome-linux64/chrome"


def fetch_title(url: str) -> str:
    # DrissionPage waits 30 s for Chrome by default, and the first call on a
    # new function took up to 57 s.
    Settings.set_browser_connect_timeout(90)
    options = ChromiumOptions(read_file=False)
    options.set_browser_path(CHROME)
    options.headless(True)
    # A fresh profile and port per call, under /tmp, removed afterwards since
    # /tmp is kept between warm calls.
    tmp = tempfile.mkdtemp(prefix="drission-", dir="/tmp")
    options.auto_port()
    options.set_tmp_path(tmp)
    # Lambda cannot run Chrome's sandbox.
    options.set_argument("--no-sandbox")
    # The zygote's renderer processes crash on Lambda.
    options.set_argument("--no-zygote")
    browser = Chromium(options)
    try:
        tab = browser.latest_tab
        tab.get(url)
        return tab.title
    finally:
        browser.quit()
        shutil.rmtree(tmp, ignore_errors=True)


def handler(event, context):
    started = time.monotonic()
    title = fetch_title(event.get("url", "https://example.com"))
    return {"title": title, "seconds": round(time.monotonic() - started, 2)}
