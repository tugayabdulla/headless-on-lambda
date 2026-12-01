# Patchright on AWS Lambda

[Patchright](https://github.com/Kaliiiiiiiiii-Vinyzu/patchright-python), a
Playwright fork patched to avoid common automation detection, with its own
Chromium build, both pinned by the Patchright version in `requirements.txt`.
Patchright drives Chromium-based browsers only.

What the recipe does, and why ([WHY.md](../../WHY.md)):

- `HOME=/tmp` when it is unset: Patchright's Node.js driver exits without a
  home directory, and Lambda leaves `HOME` unset.
- `args=["--no-zygote"]`: the zygote's renderers crash on Lambda.
- `PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright`: the browser is installed at
  build time, outside the home directory.
- `libatomic1`: the slim Python image lacks it, and the bundled Node.js needs it.
- The handler returns the browser version, which the results table reports,
  because Patchright pins its own build.

Patchright's authors recommend a headed browser for the best stealth; Lambda
has no display, so this recipe runs headless.
