"""Crawl a page with crawl4ai on AWS Lambda and return its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import asyncio
import os
import time

# crawl4ai keeps its database, cache and downloads in ~/.crawl4ai, and
# Playwright's Node.js driver needs a home directory; Lambda leaves HOME unset
# and /tmp is the only writable place.
os.environ.setdefault("HOME", "/tmp")
os.environ.setdefault("CRAWL4_AI_BASE_DIRECTORY", "/tmp")

from crawl4ai import AsyncWebCrawler, BrowserConfig, CacheMode, CrawlerRunConfig  # noqa: E402


async def fetch_title(url: str) -> tuple[str, str]:
    # The zygote's renderer processes crash on Lambda.
    browser_config = BrowserConfig(headless=True, extra_args=["--no-zygote"])
    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(url, config=CrawlerRunConfig(cache_mode=CacheMode.BYPASS))
        if not result.success:
            raise RuntimeError(result.error_message)
        version = crawler.crawler_strategy.browser_manager.browser.version
        return result.metadata["title"], f"Chromium {version}"


def handler(event, context):
    started = time.monotonic()
    title, browser = asyncio.run(fetch_title(event.get("url", "https://example.com")))
    # crawl4ai uses Playwright's own browser build, so the handler reports it.
    return {"title": title, "seconds": round(time.monotonic() - started, 2), "browser": browser}
