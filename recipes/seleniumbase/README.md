# SeleniumBase (UC Mode) on AWS Lambda

[SeleniumBase](https://github.com/seleniumbase/SeleniumBase) in UC Mode with
Chrome for Testing, pinned in the `Dockerfile` and `requirements.txt`.

What the recipe does, and why ([WHY.md](../../WHY.md)):

- `chromium_arg="--no-sandbox,--no-zygote"`: no sandbox, and the zygote's
  renderers crash on Lambda.
- `os.chdir("/tmp")`: SeleniumBase creates `downloaded_files` in the working
  directory, and `/var/task` is read-only.
- The `Dockerfile` downloads chromedriver and starts UC Mode once at build
  time: both write into SeleniumBase's package folder, which is read-only on
  Lambda.
