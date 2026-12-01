# Playwright on AWS Lambda

[Playwright](https://github.com/microsoft/playwright-python) with its own
Chromium build (the headless shell), both pinned by the Playwright version in
`requirements.txt`.

What the recipe does, and why ([WHY.md](../../WHY.md)):

- `HOME=/tmp` when it is unset: Playwright's Node.js driver exits without a
  home directory, and Lambda leaves `HOME` unset.
- `args=["--no-zygote"]`: the zygote's renderers crash on Lambda. Playwright
  already runs Chromium without its sandbox.
- `PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright`: the browser is installed at
  build time, outside the home directory.
- `libatomic1`: the slim Python image lacks it, and Playwright's bundled
  Node.js needs it.
- The handler returns the browser version, which the results table reports,
  because Playwright pins its own build.
