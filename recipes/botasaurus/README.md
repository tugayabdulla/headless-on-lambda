# botasaurus on AWS Lambda

[botasaurus](https://github.com/omkarcloud/botasaurus)'s browser `Driver` with
Chrome for Testing, pinned in the `Dockerfile` and `requirements.txt`. The
recipe uses the `Driver` directly rather than the `@browser` decorator, which
writes its output files into the working directory.

What the handler does, and why ([WHY.md](../../WHY.md)):

- Replaces `botasaurus_driver.core.browser.ensure_chrome_is_alive` with the
  same check and a 90 s limit: botasaurus waits 15 s for Chrome and the wait
  cannot be configured, while the first call on a new function took up to 57 s.
- `--no-sandbox` and `--no-zygote`: no sandbox, and the zygote's renderers
  crash on Lambda.
