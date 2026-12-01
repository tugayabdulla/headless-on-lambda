# nodriver on AWS Lambda

[nodriver](https://github.com/UltrafunkAmsterdam/nodriver) with Chrome for
Testing, pinned in the `Dockerfile` and `requirements.txt`.

What the handler does, and why ([WHY.md](../../WHY.md)):

- Starts Chrome itself and attaches nodriver to it (`host` and `port`):
  nodriver waits about 2.75 s for Chrome (0.25 s plus five tries of 0.5 s),
  and the wait cannot be configured, while the first call on a new function
  took up to 57 s. The handler waits up to 90 s for Chrome's DevTools port.
- `--no-sandbox` and `--no-zygote`: no sandbox, and the zygote's renderers
  crash on Lambda.
- `browser_executable_path`: nodriver looks for a Chrome binary even when it
  attaches to a running one.
- Stops Chrome and removes its profile from `/tmp` after each call, since
  `/tmp` is kept between warm calls.
