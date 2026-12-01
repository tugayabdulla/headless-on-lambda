# Camoufox on AWS Lambda

[Camoufox](https://github.com/daijro/camoufox), the anti-detect browser built
on Firefox, driven through its Python package. The package and the browser
build are pinned in `requirements.txt` and the `Dockerfile`.

What the recipe does, and why ([WHY.md](../../WHY.md)):

- `camoufox fetch` at build time with a temporary `HOME`: Camoufox downloads
  its browser into the user's cache directory, and on Lambda there is no home
  directory and the image is read-only. The browser is linked to
  `/opt/camoufox` and found through `CAMOUFOX_EXECUTABLE_PATH`.
- `HOME=/tmp` when it is unset, before Camoufox is imported: Playwright's
  Node.js driver and Firefox exit without a home directory.
- `playwright install-deps firefox` and `libatomic1`: the system libraries
  Firefox and Playwright's bundled Node.js need.
- An optional `github_token` build secret: `camoufox fetch` looks the release
  up on the GitHub API, whose anonymous rate limit shared CI runners hit. The
  harness passes `GITHUB_TOKEN` when it is set; the token is not stored in the
  image.

The image is large, about 3.5 GB: 2.1 GB of it are the fonts Camoufox uses to
match the operating system it presents, which is part of what it is for.
