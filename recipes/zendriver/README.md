# zendriver on AWS Lambda

[zendriver](https://github.com/cdpdriver/zendriver) with Chrome for Testing,
pinned in the `Dockerfile` and `requirements.txt`.

What the handler sets, and why ([WHY.md](../../WHY.md)):

- `sandbox=False`: Chrome runs without its sandbox.
- `browser_args=["--no-zygote"]`: the zygote's renderers crash on Lambda.
- `browser_connection_max_tries=360`: waits up to 90 s for Chrome, instead of
  2.5 s; the first call on a new function took up to 50 s.

Related zendriver issues: [#188](https://github.com/cdpdriver/zendriver/issues/188),
[#207](https://github.com/cdpdriver/zendriver/issues/207).
