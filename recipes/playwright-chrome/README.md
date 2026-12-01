# Playwright with Chrome on AWS Lambda

[Playwright](https://github.com/microsoft/playwright-python) driving Chrome for
Testing, pinned in the `Dockerfile`, instead of Playwright's own Chromium. Use
this when you need the same Chrome build as the Selenium recipes.

What the recipe does, and why ([WHY.md](../../WHY.md)):

- `executable_path` to the pinned Chrome: `playwright install chrome` would
  install whichever Chrome is current at build time.
- `args=["--no-zygote"]`: the zygote's renderers crash on Lambda. Playwright
  already runs Chrome without its sandbox.
- `HOME=/tmp` when it is unset: Playwright's Node.js driver exits without a
  home directory, and Lambda leaves `HOME` unset.
- `libatomic1`: the slim Python image lacks it, and Playwright's bundled
  Node.js needs it.
