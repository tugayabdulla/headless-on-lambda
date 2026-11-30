"""Open a page with Selenium on AWS Lambda and return its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import time

from selenium import webdriver
from selenium.webdriver.chrome.service import Service

CHROME = "/opt/chrome-linux64/chrome"
CHROMEDRIVER = "/opt/chromedriver-linux64/chromedriver"


def fetch_title(url: str) -> str:
    options = webdriver.ChromeOptions()
    options.binary_location = CHROME
    options.add_argument("--headless=new")
    # Lambda cannot run Chrome's sandbox.
    options.add_argument("--no-sandbox")
    # The zygote's renderer processes crash on Lambda.
    options.add_argument("--no-zygote")
    # The chromedriver baked into the image, so Selenium Manager does not look
    # up and download one on every cold start.
    driver = webdriver.Chrome(options=options, service=Service(CHROMEDRIVER))
    try:
        driver.get(url)
        return driver.title
    finally:
        driver.quit()


def handler(event, context):
    started = time.monotonic()
    title = fetch_title(event.get("url", "https://example.com"))
    return {"title": title, "seconds": round(time.monotonic() - started, 2)}
