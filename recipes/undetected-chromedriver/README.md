# undetected-chromedriver on AWS Lambda

[undetected-chromedriver](https://github.com/ultrafunkamsterdam/undetected-chromedriver)
with Chrome for Testing and the chromedriver of the same version, pinned in the
`Dockerfile`. Its last release, 3.5.5, is from February 2024; it still works
with Chrome 158.

What the handler does, and why ([WHY.md](../../WHY.md)):

- Copies the chromedriver to `/tmp` and passes the copy: undetected-chromedriver
  patches the driver binary in place, and the image is read-only on Lambda.
- `version_main=158`: the bundled driver's version, so nothing is downloaded.
- `HOME=/tmp` when it is unset, before the import: undetected-chromedriver
  keeps its data under the home directory, and Lambda leaves `HOME` unset.
- `--no-zygote`: the zygote's renderers crash on Lambda. undetected-chromedriver
  adds `--no-sandbox` itself.
- `multiprocessing.Lock` replaced by `threading.Lock` before the import:
  undetected-chromedriver creates a `multiprocessing.Lock` when it is imported,
  which needs `/dev/shm`, and Lambda has none, so the import itself fails.
- `setuptools`: undetected-chromedriver still imports `distutils`, which
  Python 3.12 removed.
