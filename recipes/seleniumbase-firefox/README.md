# SeleniumBase with Firefox on AWS Lambda

[SeleniumBase](https://github.com/seleniumbase/SeleniumBase) in its regular
mode with Firefox and geckodriver, pinned in the `Dockerfile`. UC Mode is
Chrome only.

What the recipe does, and why ([WHY.md](../../WHY.md)):

- `firefox_arg="-headless"`: on Linux, SeleniumBase's `headless=True` does
  not pass `-headless` to Firefox and expects a virtual display (Xvfb) instead,
  which Lambda does not have.
- Firefox on the `PATH` (`/usr/local/bin/firefox`): SeleniumBase does not pass
  `binary_location` to Firefox, so Selenium looks for one, and without one on
  the `PATH` it downloads a Firefox on every cold start.
- `HOME=/tmp` when it is unset: Firefox exits without a home directory.
- `os.chdir("/tmp")`: SeleniumBase creates `downloaded_files` in the working
  directory, and `/var/task` is read-only.
