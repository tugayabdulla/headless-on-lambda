# headless-on-lambda

Tested recipes for running Python browser automation on AWS Lambda with
container images: one Dockerfile and handler per library, pinned to versions
that were run on real Lambda.

Browsers fail on Lambda in ways a local Docker run does not show: renderer
crashes, a cold start slower than the library is willing to wait, crash dumps
that fill `/tmp` until every call fails. [WHY.md](WHY.md) explains each one
with the measurements behind it.

## Results

Each recipe is deployed to a new function (x86_64, 2048 MB), called once cold
and five times warm, then deleted, by [`harness/aws.sh`](harness/aws.sh). The
[lambda workflow](.github/workflows/lambda.yml) does this every Monday and
whenever a recipe changes on `main`, and commits the tables below.

<!-- grid:start -->
| Library | Chrome | Chromium | Firefox | WebKit |
| --- | --- | --- | --- | --- |
| botasaurus 4.0.97 | [✅](recipes/botasaurus) | – | n/a | n/a |
| camoufox 0.5.9 | n/a | n/a | [✅](recipes/camoufox) | n/a |
| crawl4ai 0.9.6 | – | [✅](recipes/crawl4ai) | – | – |
| DrissionPage 4.1.1.4 | [✅](recipes/drissionpage) | – | n/a | n/a |
| nodriver 0.50.99 | [✅](recipes/nodriver) | – | n/a | n/a |
| patchright 1.64.4 | – | [✅](recipes/patchright) | n/a | n/a |
| playwright 1.65.2 | [✅](recipes/playwright-chrome) | [✅](recipes/playwright) | [✅](recipes/playwright-firefox) | [✅](recipes/playwright-webkit) |
| pydoll-python 3.0.1 | [✅](recipes/pydoll) | – | n/a | n/a |
| selenium 4.54.0 | [✅](recipes/selenium) | – | [✅](recipes/selenium-firefox) | n/a |
| seleniumbase 4.59.2 | [✅](recipes/seleniumbase) | – | [✅](recipes/seleniumbase-firefox) | n/a |
| undetected-chromedriver 3.5.5 | [✅](recipes/undetected-chromedriver) | – | n/a | n/a |
| zendriver 0.18.0 | [✅](recipes/zendriver) | – | n/a | n/a |

✅ passes on Lambda, ❌ fails, – not tested yet, n/a the library cannot drive that browser.
<!-- grid:end -->

Each recipe runs on a new function: one cold call, then five warm calls on the
same execution environment. *Peak memory* is the highest *Max Memory Used*
Lambda reported; *left behind* is what the first five calls left for the sixth,
processes still running and files in `/tmp`, which a function that stays warm
keeps accumulating ([WHY.md](WHY.md), section 3).

<!-- results:start -->
| Recipe | Library | Browser | Real Lambda | Cold call | Warm call (median of 5) | Peak memory | Left behind after 5 calls | Tested |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [botasaurus](recipes/botasaurus) | botasaurus==4.0.97 | Chrome 158.0.8127.36 | ✅ passed | 3.9 s | 1.7 s | 678 MB | nothing | 2026-12-01 |
| [camoufox](recipes/camoufox) | camoufox==0.5.9 | Firefox (Camoufox 158.0.1-beta.41) | ✅ passed | 16.9 s | 4.0 s | 1,247 MB | /tmp 16 MB | 2026-12-01 |
| [crawl4ai](recipes/crawl4ai) | crawl4ai==0.9.6 | Chromium 159.0.8154.6 | ✅ passed | 7.4 s | 1.8 s | 843 MB | nothing | 2026-12-01 |
| [drissionpage](recipes/drissionpage) | DrissionPage==4.1.1.4 | Chrome 158.0.8127.36 | ✅ passed | 5.0 s | 2.7 s | 656 MB | nothing | 2026-12-01 |
| [nodriver](recipes/nodriver) | nodriver==0.50.99 | Chrome 158.0.8127.36 | ✅ passed | 4.4 s | 1.2 s | 597 MB | nothing | 2026-12-01 |
| [patchright](recipes/patchright) | patchright==1.64.4 | Chromium 156.0.8078.4 | ✅ passed | 4.0 s | 1.1 s | 504 MB | nothing | 2026-12-01 |
| [playwright-chrome](recipes/playwright-chrome) | playwright==1.65.2 | Chrome 158.0.8127.36 | ✅ passed | 5.5 s | 1.5 s | 629 MB | nothing | 2026-12-01 |
| [playwright-firefox](recipes/playwright-firefox) | playwright==1.65.2 | Firefox 159.0 | ✅ passed | 8.4 s | 3.2 s | 658 MB | nothing | 2026-12-01 |
| [playwright-webkit](recipes/playwright-webkit) | playwright==1.65.2 | WebKit 27.2 | ✅ passed | 8.4 s | 1.5 s | 672 MB | /tmp 2 MB | 2026-12-01 |
| [playwright](recipes/playwright) | playwright==1.65.2 | Chromium 159.0.8154.6 | ✅ passed | 4.1 s | 1.2 s | 498 MB | nothing | 2026-12-01 |
| [pydoll](recipes/pydoll) | pydoll-python==3.0.1 | Chrome 158.0.8127.36 | ✅ passed | 4.2 s | 1.6 s | 685 MB | nothing | 2026-12-01 |
| [selenium-firefox](recipes/selenium-firefox) | selenium==4.54.0 | Firefox 161.0 | ✅ passed | 8.7 s | 4.9 s | 667 MB | nothing | 2026-12-01 |
| [selenium](recipes/selenium) | selenium==4.54.0 | Chrome 158.0.8127.36 | ✅ passed | 5.2 s | 1.2 s | 562 MB | nothing | 2026-12-01 |
| [seleniumbase-firefox](recipes/seleniumbase-firefox) | seleniumbase==4.59.2 | Firefox 161.0 | ✅ passed | 8.6 s | 6.1 s | 706 MB | nothing | 2026-12-01 |
| [seleniumbase](recipes/seleniumbase) | seleniumbase==4.59.2 | Chrome 158.0.8127.36 | ✅ passed | 7.0 s | 3.9 s | 801 MB | nothing | 2026-12-01 |
| [undetected-chromedriver](recipes/undetected-chromedriver) | undetected-chromedriver==3.5.5 | Chrome 158.0.8127.36 | ✅ passed | 3.9 s | 1.6 s | 715 MB | /tmp 28 MB | 2026-12-01 |
| [zendriver](recipes/zendriver) | zendriver==0.18.0 | Chrome 158.0.8127.36 | ✅ passed | 3.9 s | 1.4 s | 592 MB | nothing | 2026-12-01 |
<!-- results:end -->

Next up, one at a time: Camoufox, nodriver, pydoll.

## Using a recipe

Copy a recipe folder, put your code in `handler.py`, then build, push and
create the function:

```sh
cd recipes/zendriver
docker build --platform linux/amd64 -t my-scraper .

aws ecr create-repository --repository-name my-scraper
aws ecr get-login-password | docker login --username AWS --password-stdin <account>.dkr.ecr.<region>.amazonaws.com
docker tag my-scraper <account>.dkr.ecr.<region>.amazonaws.com/my-scraper:v1
docker push <account>.dkr.ecr.<region>.amazonaws.com/my-scraper:v1

aws lambda create-function --function-name my-scraper --package-type Image \
    --code ImageUri=<account>.dkr.ecr.<region>.amazonaws.com/my-scraper:v1 \
    --role <role with AWSLambdaBasicExecutionRole> \
    --memory-size 2048 --timeout 120

aws lambda invoke --function-name my-scraper \
    --cli-binary-format raw-in-base64-out --payload '{"url": "https://example.com"}' out.json
```

Keep the timeout at 120 s or more: the first call after a deploy took from 5 s
to about a minute (57 s) in our runs (see [WHY.md](WHY.md#2-chrome-starts-slowly-on-a-new-or-cold-function)).

## Testing a recipe

```sh
harness/local.sh zendriver   # local Lambda emulator, restricted like Lambda
harness/aws.sh zendriver     # real Lambda: deploy, call, record, delete
harness/aws.sh --teardown    # remove the ECR repository and IAM role aws.sh creates
python3 harness/table.py     # rebuild the results table from results/*.json
```

`local.sh` needs Docker. `aws.sh` also needs the AWS CLI with credentials, and
creates an ECR repository and an IAM role named `headless-on-lambda`. A run
costs a fraction of a cent in Lambda time, plus ECR storage for the images
it pushes.

The local run catches read-only filesystem and missing-dependency problems.
It cannot show the renderer crash or the slow cold start, which only appear
on real Lambda.

## Contributing a recipe

Add a folder under `recipes/` with a `Dockerfile`, `handler.py`,
`requirements.txt` and `README.md`, following the existing ones, and check it
with `harness/local.sh`. A pull request is tested on real Lambda once a
maintainer has read it and approved the run (every new push needs a new
approval), and the result shows up as a check on the pull request.

## License

MIT
