"""Open a page with undetected-chromedriver on AWS Lambda and return its title.

Each setting below fixes a failure seen on real Lambda; WHY.md has the details.
"""

import multiprocessing
import os
import shutil
import signal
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

CHROME_DIR = "/opt/chrome-linux64/"
CHROME = CHROME_DIR + "chrome"
CHROMEDRIVER = "/opt/chromedriver-linux64/chromedriver"
CHROME_MAJOR = 158


def running(pid: int) -> bool:
    try:
        with open(f"/proc/{pid}/stat") as f:
            return f.read().rsplit(")", 1)[1].split()[0] != "Z"
    except (OSError, IndexError):
        return False


def chrome_processes() -> list[int]:
    """Every process running a binary from Chrome's directory."""
    pids = []
    for pid in os.listdir("/proc"):
        if pid.isdigit():
            try:
                exe = os.readlink(f"/proc/{pid}/exe")
            except OSError:
                continue
            if exe.startswith(CHROME_DIR):
                pids.append(int(pid))
    return pids


def stop(driver) -> None:
    """driver.quit() sends Chrome SIGTERM and returns without waiting, and
    Lambda freezes the environment as soon as the handler returns: Chrome's
    helper processes were still running on later calls, holding up to 1.2 GB,
    and not all of them are in Chrome's process group. So wait up to 5 s for
    Chrome to exit, then kill whatever still runs from Chrome's directory; the
    function runs nothing else."""
    pid = driver.browser_pid
    driver.quit()
    deadline = time.monotonic() + 5
    while running(pid) and time.monotonic() < deadline:
        time.sleep(0.05)
    for leftover in chrome_processes():
        try:
            os.kill(leftover, signal.SIGKILL)
        except ProcessLookupError:
            pass
    # quit() also kills chromedriver, our child, without collecting its exit.
    try:
        driver.service.process.wait(timeout=5)
    except Exception:
        pass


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
        stop(driver)


def handler(event, context):
    started = time.monotonic()
    title = fetch_title(event.get("url", "https://example.com"))
    return {"title": title, "seconds": round(time.monotonic() - started, 2)}
