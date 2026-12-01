"""Open a page with botasaurus on AWS Lambda and return its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import json
import time
import urllib.request

import botasaurus_driver.core.browser as botasaurus_browser
from botasaurus_driver import Driver

CHROME = "/opt/chrome-linux64/chrome"


def wait_for_chrome(url: str, duration: float = 90) -> dict:
    """botasaurus waits 15 s for Chrome and the wait cannot be configured,
    while the first call on a new function took up to 57 s; same check, 90 s."""
    deadline = time.monotonic() + duration
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=5) as response:
                return json.loads(response.read().decode())
        except OSError:
            time.sleep(0.1)
    raise Exception(f"Failed to connect to Chrome URL: {url}.")


botasaurus_browser.ensure_chrome_is_alive = wait_for_chrome


def fetch_title(url: str) -> str:
    driver = Driver(
        headless=True,
        chrome_executable_path=CHROME,
        # Lambda cannot run Chrome's sandbox, and the zygote's renderer
        # processes crash there.
        arguments=["--no-sandbox", "--no-zygote"],
    )
    try:
        driver.get(url)
        return driver.title
    finally:
        driver.close()


def handler(event, context):
    started = time.monotonic()
    title = fetch_title(event.get("url", "https://example.com"))
    return {"title": title, "seconds": round(time.monotonic() - started, 2)}
