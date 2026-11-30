"""Open a page with Selenium and Firefox on AWS Lambda and return its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import os
import time

from selenium import webdriver
from selenium.webdriver.firefox.service import Service

FIREFOX = "/opt/firefox/firefox"
GECKODRIVER = "/usr/local/bin/geckodriver"


def fetch_title(url: str) -> str:
    # Firefox exits at start without a home directory, and Lambda leaves HOME
    # unset; /tmp is the only writable place.
    os.environ.setdefault("HOME", "/tmp")
    options = webdriver.FirefoxOptions()
    options.binary_location = FIREFOX
    options.add_argument("-headless")
    # The geckodriver baked into the image, so Selenium Manager does not look
    # up and download one on every cold start.
    driver = webdriver.Firefox(options=options, service=Service(GECKODRIVER))
    try:
        driver.get(url)
        return driver.title
    finally:
        driver.quit()


def handler(event, context):
    started = time.monotonic()
    title = fetch_title(event.get("url", "https://example.com"))
    return {"title": title, "seconds": round(time.monotonic() - started, 2)}
