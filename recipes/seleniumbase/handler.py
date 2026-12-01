"""Open a page with SeleniumBase (UC Mode) on AWS Lambda and return its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import os
import resource
import time

from seleniumbase import Driver

# No core dumps: Chrome's helper processes still crash as the browser shuts
# down, and with the working directory in /tmp (below) each crash wrote a
# 78 MB core.chrome.N there, filling /tmp within a few warm calls. Chrome and
# the driver inherit this limit.
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

CHROME = "/opt/chrome-linux64/chrome"


def fetch_title(url: str) -> str:
    # SeleniumBase creates a downloaded_files folder in the working directory,
    # and /var/task is read-only on Lambda.
    os.chdir("/tmp")
    driver = Driver(
        uc=True,
        headless=True,
        binary_location=CHROME,
        # Lambda cannot run Chrome's sandbox, and the zygote's renderer
        # processes crash there.
        chromium_arg="--no-sandbox,--no-zygote",
    )
    try:
        driver.get(url)
        return driver.title
    finally:
        driver.quit()


def handler(event, context):
    started = time.monotonic()
    title = fetch_title(event.get("url", "https://example.com"))
    return {"title": title, "seconds": round(time.monotonic() - started, 2)}
