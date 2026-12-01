# Why browsers break on AWS Lambda

Everything here was measured on real Lambda (x86_64, 2048 MB, us-east-1) with
Chrome for Testing 158 between 2026-11-30 and 2026-12-01, unless it says
otherwise. Each recipe applies the fixes it needs.

## 1. The zygote's renderers crash

**Symptom:** the browser starts, then the connection drops: zendriver reports
`ValueError: no websocket connection` or `ConnectionClosedError`, and every
call fails, warm or cold.

**Cause:** Chrome normally starts a "zygote" process that forks each page's
renderer. On Lambda those renderers crash. A plain Docker container, including
the local Lambda emulator, does not show this.

**Fix:** `--no-zygote`. Measured with zendriver, 3 calls each on a warm function:

| Extra Chrome flags | Result |
| --- | --- |
| none | 0/3 |
| `--disable-gpu` | 0/3 |
| `--no-zygote` | 3/3 |
| `--single-process` | 3/3 |
| `--no-zygote --single-process` | 3/3 |

`--disable-gpu`, often recommended for Lambda, made no difference.
`--single-process` also works but puts the whole browser in one process, so
the recipes use `--no-zygote`.

## 2. Chrome starts slowly on a new or cold function

**Symptom:** `Failed to connect to browser` (zendriver), or a slow first call.

**Cause:** Lambda loads a container image's files on demand. The first time
Chrome starts after a deploy, its files are still being fetched: we measured
26 s for Chrome alone to start, against 0.5 s once warm, and first calls of
5 s to about a minute (57 s) for the full recipes, varying from one deploy to
the next. The libraries give up much sooner by default:

| Library | Default wait for the browser | Setting |
| --- | --- | --- |
| zendriver | 2.5 s (10 tries of 0.25 s) | `browser_connection_max_tries` |
| nodriver | about 2.75 s (0.25 s, then 5 tries of 0.5 s) | none |
| pydoll | 10 s | `start_timeout` |
| botasaurus | 15 s | none |
| DrissionPage | 30 s | `Settings.set_browser_connect_timeout` |

**Fix:** wait longer for the browser (the zendriver, pydoll and DrissionPage
recipes wait up to 90 s) and give the function a timeout of at least 120 s. nodriver's wait
cannot be changed, so its recipe starts Chrome itself, waits for its DevTools
port, then attaches nodriver to it. botasaurus's wait cannot be changed either;
its recipe replaces the function that waits with one that waits up to 90 s.

## 3. Crash dumps fill `/tmp`, then every call fails

**Symptom:** the function works for a while after a failure, then fails on
every call with `No space left on device` until Lambda replaces the execution
environment.

**Cause:** each Chrome crash (see 1 and 2) writes a core dump, `core.chrome.N`,
into `/tmp`; we saw 82 to 318 MB each. `/tmp` is 512 MB by default and survives
between calls on a warm environment, so a few crashes fill it. Chrome then
cannot even create its profile lock.

A core dump goes to the crashing process's working directory. On Lambda that
is normally `/var/task`, which is read-only, so no dump is written. A recipe
that changes directory to `/tmp` (SeleniumBase has to, see 4) gets them there:
even with 1 and 2 fixed, Chrome's helper processes still crash as the browser
shuts down. The SeleniumBase recipe left 863 MB of `core.chrome.N` files
(78 MB each) after its first call and 2.4 GB by its fifth warm call, and an
earlier run of it had a warm call fail with `Unable to receive message from
renderer` while Lambda's reported memory use grew on every call.

**Fix:** fixing 1 and 2 removes the crashes that stop Chrome from starting.
To stop the dumps, turn them off before starting the browser; child processes
inherit the limit:

```python
import resource
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
```

The harness logs before every call what earlier calls left running and left
in `/tmp` (`harness/probe.py`), so a recipe that fills `/tmp` shows up in its
results.

## 4. Read-only files

Lambda's filesystem is read-only except `/tmp`.

- **SeleniumBase** creates `downloaded_files` in the working directory
  (`/var/task`), and UC Mode writes a patched driver, `uc_driver`, into its
  own package folder. The recipe changes to `/tmp` before starting the driver,
  and downloads chromedriver and starts UC Mode once while the image is built,
  so the patched driver is already there.
- **Selenium** gets the chromedriver baked into the image, so nothing is
  downloaded at run time.
- **SeleniumBase with Firefox** does not pass `binary_location` to Firefox,
  so Selenium Manager looks for a Firefox and, finding none on the `PATH`,
  downloads one into the home directory on every cold start. The recipe puts
  the pinned Firefox on the `PATH`. On Linux, SeleniumBase's `headless=True`
  also leaves `-headless` out for Firefox and expects a virtual display, so the
  recipe passes `firefox_arg="-headless"`.

## 5. Firefox and Playwright need a home directory

**Symptom:** with Selenium and Firefox, `Process unexpectedly closed with
status 1` as the driver starts; Firefox itself prints `Could not determine
HOME directory`. With Playwright, `Connection closed while reading from the
driver`; its Node.js driver prints `uv_os_homedir returned ENOENT`.

**Cause:** Lambda leaves `HOME` unset. Chrome does not mind; Firefox and
Node.js exit.

**Fix:** set `HOME` to `/tmp` before starting them, as the `selenium-firefox`
and `playwright` recipes do when it is unset. Firefox needed nothing else on
Lambda: it does not have Chrome's renderer crash (1).

## 6. No `/dev/shm`: no multiprocessing locks

**Symptom:** `FileNotFoundError: [Errno 2] No such file or directory` from
`multiprocessing/synchronize.py`, here when `undetected_chromedriver` is
imported.

**Cause:** Lambda has no `/dev/shm`, and Python's `multiprocessing.Lock` (and
`Queue`, `Semaphore` and so on) are built on POSIX semaphores, which live
there. undetected-chromedriver creates such a lock at import time. The local
harness gives its container a small `/dev/shm`, so only real Lambda shows this.

**Fix:** the `undetected-chromedriver` recipe swaps `multiprocessing.Lock` for
`threading.Lock` before the import; the lock only matters when several
processes patch the driver at once, which a Lambda handler does not do.

## 7. No sandbox

The recipes run Chrome without its sandbox (`--no-sandbox`, `sandbox=False`),
as Lambda setups commonly do. We have not measured Chrome with the sandbox on.

## Local testing only

`harness/local.sh` runs a recipe through the Lambda Runtime Interface Emulator
in a container restricted like Lambda. Two things differ from real Lambda:

- **`HOME`:** Lambda leaves it unset, and Chrome works. If it is set to a
  directory Chrome cannot write to (in a container running as a non-root
  user, `HOME=/`), Chrome's crash handler aborts at start
  (`chrome_crashpad_handler: --database is required`). The harness unsets
  `HOME` like Lambda does; setting `CHROME_CONFIG_HOME` to a directory under
  `/tmp` works as well.
- **Zombie processes:** under the emulator, Chrome's child processes are left
  as zombies after each call (about 11 per call), because the emulator, as
  PID 1, does not reap them. Lambda's own init does, so this does not happen
  on real Lambda.

The emulator also cannot show the zygote crash (1) or the slow first start (2):
only `harness/aws.sh` catches those.
