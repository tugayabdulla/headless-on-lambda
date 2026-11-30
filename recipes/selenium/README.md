# Selenium on AWS Lambda

[Selenium](https://github.com/SeleniumHQ/selenium) with Chrome for Testing and
the chromedriver of the same version, both pinned in the `Dockerfile`.

What the handler sets, and why ([WHY.md](../../WHY.md)):

- `--headless=new` and `--no-sandbox`: Chrome runs headless, without its sandbox.
- `--no-zygote`: the zygote's renderers crash on Lambda.
- `Service(CHROMEDRIVER)`: the chromedriver baked into the image, so Selenium
  Manager does not download one at run time.

<!-- test of pull request validation, not for merging -->
