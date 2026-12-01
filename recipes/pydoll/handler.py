"""Open a page with pydoll on AWS Lambda and return its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import asyncio
import time

from pydoll.browser.chromium import Chrome
from pydoll.browser.options import ChromiumOptions

CHROME = "/opt/chrome-linux64/chrome"


async def fetch_title(url: str) -> str:
    options = ChromiumOptions()
    options.binary_location = CHROME
    options.headless = True
    # Lambda cannot run Chrome's sandbox.
    options.add_argument("--no-sandbox")
    # The zygote's renderer processes crash on Lambda.
    options.add_argument("--no-zygote")
    # Chrome can take far longer to start on a cold or freshly deployed
    # function than pydoll's default wait.
    options.start_timeout = 90
    async with Chrome(options=options) as browser:
        tab = await browser.start()
        await tab.go_to(url)
        return await tab.title()


def handler(event, context):
    started = time.monotonic()
    title = asyncio.run(fetch_title(event.get("url", "https://example.com")))
    return {"title": title, "seconds": round(time.monotonic() - started, 2)}
