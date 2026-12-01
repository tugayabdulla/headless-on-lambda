"""Open a page with undetected-chromedriver on AWS Lambda and return its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import multiprocessing
import os
import shutil
import threading
import time

# undetected-chromedriver keeps its data under the home directory, and Lambda
# leaves HOME unset; /tmp is the only writable place.
os.environ.setdefault("HOME", "/tmp")

# undetected-chromedriver creates a multiprocessing.Lock when it is imported,
# which needs /dev/shm, and Lambda has none: the import fails with
# FileNotFoundError. The lock only guards patching from several processes at
# once, so a thread lock does here.
multiprocessing.Lock = threading.Lock

import undetected_chromedriver as uc  # noqa: E402

CHROME = "/opt/chrome-linux64/chrome"
CHROMEDRIVER = "/opt/chromedriver-linux64/chromedriver"
CHROME_MAJOR = 158


def fetch_title(url: str) -> str:
    # undetected-chromedriver patches the driver binary in place, and the image
    # is read-only on Lambda: it patches a copy in /tmp.
    driver_copy = "/tmp/chromedriver"
    if not os.path.exists(driver_copy):
        shutil.copy(CHROMEDRIVER, driver_copy)
    options = uc.ChromeOptions()
    # The zygote's renderer processes crash on Lambda. (--no-sandbox is added
    # by undetected-chromedriver itself.)
    options.add_argument("--no-zygote")
    driver = uc.Chrome(
        options=options,
        headless=True,
        browser_executable_path=CHROME,
        driver_executable_path=driver_copy,
        # The bundled chromedriver's version, so nothing is downloaded.
        version_main=CHROME_MAJOR,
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
