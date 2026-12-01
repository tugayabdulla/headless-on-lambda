# crawl4ai on AWS Lambda

[crawl4ai](https://github.com/unclecode/crawl4ai), the crawler that turns pages
into Markdown for LLMs, with Playwright's Chromium. crawl4ai and Playwright are
pinned in `requirements.txt`.

What the recipe does, and why ([WHY.md](../../WHY.md)):

- `HOME=/tmp` and `CRAWL4_AI_BASE_DIRECTORY=/tmp` when unset, before the
  import: crawl4ai keeps its database, cache and downloads in `~/.crawl4ai`,
  Playwright's Node.js driver needs a home directory, and Lambda leaves `HOME`
  unset.
- `extra_args=["--no-zygote"]`: the zygote's renderers crash on Lambda.
- `CacheMode.BYPASS`: every call fetches the page instead of reading
  crawl4ai's cache, which would otherwise live in `/tmp` between warm calls.
- `playwright install --with-deps chromium` at build time, outside the home
  directory, and `libatomic1` for Playwright's bundled Node.js.
