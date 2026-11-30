# zendriver on AWS Lambda

[zendriver](https://github.com/cdpdriver/zendriver) with Chrome for Testing,
pinned in the `Dockerfile` and `requirements.txt`.

What the handler sets, and why ([WHY.md](../../WHY.md)):

- `sandbox=False`: Chrome runs without its sandbox.
- `browser_args=["--no-zygote"]`: the zygote's renderers crash on Lambda.
- `browser_connection_max_tries=180`: waits up to 45 s for Chrome, instead of
  2.5 s; Chrome took up to 25 s to start on a new function.

Related zendriver issues: [#188](https://github.com/cdpdriver/zendriver/issues/188),
[#207](https://github.com/cdpdriver/zendriver/issues/207).
