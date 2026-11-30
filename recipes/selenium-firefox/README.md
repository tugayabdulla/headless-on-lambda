# Selenium with Firefox on AWS Lambda

[Selenium](https://github.com/SeleniumHQ/selenium) with Firefox and
[geckodriver](https://github.com/mozilla/geckodriver), both pinned in the
`Dockerfile`.

What the handler sets, and why ([WHY.md](../../WHY.md)):

- `HOME=/tmp` when it is unset: Firefox exits at start without a home
  directory, and Lambda leaves `HOME` unset.
- `-headless`: Firefox runs headless.
- `Service(GECKODRIVER)`: the geckodriver baked into the image, so Selenium
  Manager does not download one at run time.
