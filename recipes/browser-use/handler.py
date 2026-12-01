"""Open a page with browser-use's browser on AWS Lambda and return its title.

No LLM: the handler drives the browser that browser-use launches and its
browser-harness daemon directly, which is the part that has to work on Lambda.
Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import asyncio
import os
import time

# browser-use keeps its config and telemetry id under the home directory, and
# Lambda leaves HOME unset; /tmp is the only writable place.
os.environ.setdefault("HOME", "/tmp")
os.environ.setdefault("ANONYMIZED_TELEMETRY", "false")

from browser_use import Browser  # noqa: E402
from browser_use.browser import browser as browser_module  # noqa: E402
from browser_use.browser import local  # noqa: E402

CHROME = "/opt/chrome-linux64/chrome"

# browser-use starts Chrome with a fixed set of flags. Lambda cannot run
# Chrome's sandbox, and the zygote's renderer processes crash there.
_chrome_args = local.chrome_args


def chrome_args(*args, **kwargs):
    flags = _chrome_args(*args, **kwargs)
    extra = [f for f in ("--no-sandbox", "--no-zygote") if f not in flags]
    return [*flags[:-1], *extra, flags[-1]]  # the last one is the start URL


local.chrome_args = chrome_args
# browser-use waits 30 s for Chrome, and the first call on a new function took
# up to 57 s.
local.START_TIMEOUT_S = 90


async def fetch_title(url: str) -> str:
    # Browser() alone means browser-use's cloud browser; "chromium" launches one here.
    browser = Browser("chromium", executable_path=CHROME, headless=True)
    await browser.start()
    try:
        name = browser._daemon_name()

        def cdp(method, **params):
            return browser_module._daemon_cdp(name, method, **params)

        cdp("Page.navigate", url=url)
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            state = cdp("Runtime.evaluate", expression="document.readyState", returnByValue=True)
            if state["result"].get("value") == "complete":
                break
            await asyncio.sleep(0.1)
        title = cdp("Runtime.evaluate", expression="document.title", returnByValue=True)
        return title["result"]["value"]
    finally:
        await browser.stop()


def handler(event, context):
    started = time.monotonic()
    title = asyncio.run(fetch_title(event.get("url", "https://example.com")))
    return {"title": title, "seconds": round(time.monotonic() - started, 2)}
