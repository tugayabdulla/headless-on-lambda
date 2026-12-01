# Playwright with WebKit on AWS Lambda

[Playwright](https://github.com/microsoft/playwright-python) with its own
WebKit build, the engine behind Safari, both pinned by the Playwright version
in `requirements.txt`. Playwright is the only Python library that can drive
WebKit on Linux.

What the recipe does, and why ([WHY.md](../../WHY.md)):

- `HOME=/tmp` when it is unset: Playwright's Node.js driver exits without a
  home directory, and Lambda leaves `HOME` unset.
- `PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright`: the browser is installed at
  build time, outside the home directory.
- `libatomic1`: the slim Python image lacks it, and Playwright's bundled
  Node.js needs it.
- The handler returns the browser version, which the results table reports,
  because Playwright pins its own build.
