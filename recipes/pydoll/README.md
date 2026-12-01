# pydoll on AWS Lambda

[pydoll](https://github.com/autoscrape-labs/pydoll) with Chrome for Testing,
pinned in the `Dockerfile` and `requirements.txt`.

What the handler sets, and why ([WHY.md](../../WHY.md)):

- `--no-sandbox`: Chrome runs without its sandbox.
- `--no-zygote`: the zygote's renderers crash on Lambda.
- `start_timeout = 90`: pydoll waits 10 s for Chrome by default, and the first
  call on a new function took up to 57 s.
