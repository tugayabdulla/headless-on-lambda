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
commits the table below.

<!-- results:start -->
| Recipe | Library | Chrome | Real Lambda | Cold call | Warm call (median of 5) | Tested |
| --- | --- | --- | --- | --- | --- | --- |
| [selenium](recipes/selenium) | selenium==4.54.0 | 158.0.8127.36 | ✅ passed | 10.3 s | 1.6 s | 2026-12-01 |
| [seleniumbase](recipes/seleniumbase) | seleniumbase==4.59.2 | 158.0.8127.36 | ✅ passed | 12.4 s | 3.0 s | 2026-12-01 |
| [zendriver](recipes/zendriver) | zendriver==0.18.0 | 158.0.8127.36 | ✅ passed | 11.2 s | 1.4 s | 2026-12-01 |
<!-- results:end -->

Next up, one at a time: Playwright, nodriver, pydoll.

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
    --memory-size 2048 --timeout 60

aws lambda invoke --function-name my-scraper \
    --cli-binary-format raw-in-base64-out --payload '{"url": "https://example.com"}' out.json
```

Keep the timeout at 60 s or more: the first call after a deploy can take
25 s (see [WHY.md](WHY.md#2-chrome-starts-slowly-on-a-new-or-cold-function)).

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

## License

MIT
