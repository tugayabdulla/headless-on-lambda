"""Open a page with zendriver on AWS Lambda and return its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import asyncio
import time

import zendriver as zd

CHROME = "/opt/chrome-linux64/chrome"


async def fetch_title(url: str) -> str:
    browser = await zd.start(
        headless=True,
        # Lambda cannot run Chrome's sandbox.
        sandbox=False,
        browser_executable_path=CHROME,
        # The zygote's renderer processes crash on Lambda.
        browser_args=["--no-zygote"],
        # Chrome can take far longer than zendriver's default 2.5 s to start
        # on a cold or freshly deployed function (up to 50 s seen): wait up to 90 s.
        browser_connection_max_tries=360,
    )
    try:
        tab = await browser.get(url)
        return await tab.evaluate("document.title")
    finally:
        await browser.stop()


def handler(event, context):
    started = time.monotonic()
    title = asyncio.run(fetch_title(event.get("url", "https://example.com")))
    return {"title": title, "seconds": round(time.monotonic() - started, 2)}
