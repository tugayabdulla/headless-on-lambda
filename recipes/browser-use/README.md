# browser-use on AWS Lambda

[browser-use](https://github.com/browser-use/browser-use) 1.0's local browser
with Chrome for Testing, pinned in the `Dockerfile` and `requirements.txt`.
The recipe needs no LLM or API key: it starts the browser that browser-use
launches for its agent, together with its browser-harness daemon, and sends
CDP commands through that daemon. That is the part of browser-use that has to
work on Lambda; an `Agent` on top of it only adds calls to an LLM.

What the handler does, and why ([WHY.md](../../WHY.md)):

- `Browser("chromium", ...)`: `Browser()` with no kind is browser-use's cloud
  browser, a paid service; `"chromium"` launches a local one.
- `HOME=/tmp` and `ANONYMIZED_TELEMETRY=false` when unset, before the import:
  browser-use keeps its config under the home directory, which Lambda leaves
  unset, and the recipe sends no telemetry.
- Wraps `browser_use.browser.local.chrome_args` to add `--no-sandbox` and
  `--no-zygote`: browser-use starts Chrome with a fixed set of flags, Lambda
  cannot run Chrome's sandbox, and the zygote's renderers crash there.
- `browser_use.browser.local.START_TIMEOUT_S = 90`: browser-use waits 30 s for
  Chrome, and the first call on a new function took up to 57 s.

The flags, the wait and the CDP helper (`_daemon_cdp`) are internal to
browser-use 1.0.9, so a newer version may move them.
