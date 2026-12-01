# DrissionPage on AWS Lambda

[DrissionPage](https://github.com/g1879/DrissionPage) with Chrome for Testing,
pinned in the `Dockerfile` and `requirements.txt`.

What the handler sets, and why ([WHY.md](../../WHY.md)):

- `Settings.set_browser_connect_timeout(90)`: DrissionPage waits 30 s for
  Chrome by default, and the first call on a new function took up to 57 s.
- `--no-sandbox` and `--no-zygote`: no sandbox, and the zygote's renderers
  crash on Lambda.
- `ChromiumOptions(read_file=False)` and `set_browser_path`: no configuration
  file, and the pinned Chrome.
- A profile per call under `/tmp`, removed afterwards: `/tmp` is kept between
  warm calls.
