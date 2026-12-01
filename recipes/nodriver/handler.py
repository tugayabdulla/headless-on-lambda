"""Open a page with nodriver on AWS Lambda and return its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import asyncio
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.request

import nodriver as uc

CHROME = "/opt/chrome-linux64/chrome"


def start_chrome(timeout: float = 90) -> tuple[subprocess.Popen, int, str]:
    """Start Chrome and wait for its DevTools port.

    nodriver waits about 2.75 s for Chrome and the wait cannot be configured,
    while Chrome can take far longer to start on a cold or freshly deployed
    function. So Chrome is started here, and nodriver attaches to it.
    """
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    profile = tempfile.mkdtemp(prefix="chrome-", dir="/tmp")
    process = subprocess.Popen(
        [
            CHROME,
            "--headless=new",
            # Lambda cannot run Chrome's sandbox.
            "--no-sandbox",
            # The zygote's renderer processes crash on Lambda.
            "--no-zygote",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={profile}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=1)
            return process, port, profile
        except OSError:
            if process.poll() is not None:
                break
            time.sleep(0.25)
    process.kill()
    shutil.rmtree(profile, ignore_errors=True)
    raise RuntimeError("Chrome did not start")


async def fetch_title(url: str, port: int) -> str:
    # nodriver looks for a Chrome binary even when attaching to a running one.
    browser = await uc.start(host="127.0.0.1", port=port, browser_executable_path=CHROME)
    tab = await browser.get(url)
    return await tab.evaluate("document.title")


def handler(event, context):
    started = time.monotonic()
    process, port, profile = start_chrome()
    try:
        title = asyncio.run(fetch_title(event.get("url", "https://example.com"), port))
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
        shutil.rmtree(profile, ignore_errors=True)
    return {"title": title, "seconds": round(time.monotonic() - started, 2)}
