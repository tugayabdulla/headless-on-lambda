# Playwright with Firefox on AWS Lambda

[Playwright](https://github.com/microsoft/playwright-python) with its own
Firefox build, both pinned by the Playwright version in `requirements.txt`.

What the recipe does, and why ([WHY.md](../../WHY.md)):

- `HOME=/tmp` when it is unset: Playwright's Node.js driver and Firefox both
  exit without a home directory, and Lambda leaves `HOME` unset.
- `PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright`: the browser is installed at
  build time, outside the home directory.
- `libatomic1`: the slim Python image lacks it, and Playwright's bundled
  Node.js needs it.
- The handler returns the browser version, which the results table reports,
  because Playwright pins its own build.
