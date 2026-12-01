#!/usr/bin/env bash
# Deploy a recipe to real AWS Lambda, invoke it once on a fresh execution
# environment (cold) and five times more (warm), write results/RECIPE.json and
# delete the function and its image again. Exits non-zero if an invocation fails.
#
# usage: harness/aws.sh RECIPE [URL]
#        harness/aws.sh --teardown      # delete the shared ECR repository and IAM role
#
# Uses the default AWS credentials and AWS_REGION (default us-east-1). Creates,
# when missing, an ECR repository and an IAM role named headless-on-lambda.

set -euo pipefail

name=headless-on-lambda
region=${AWS_REGION:-us-east-1}
root=$(cd "$(dirname "$0")/.." && pwd)
aws() { command aws --region "$region" "$@"; }

if [ "${1:-}" = "--teardown" ]; then
    aws ecr delete-repository --repository-name "$name" --force >/dev/null 2>&1 || true
    aws iam detach-role-policy --role-name "$name" \
        --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole 2>/dev/null || true
    aws iam delete-role --role-name "$name" 2>/dev/null || true
    echo "deleted the $name repository and role"
    exit 0
fi

recipe=${1:?usage: harness/aws.sh RECIPE [URL]}
url=${2:-https://example.com}
function="$name-$recipe"
account=$(aws sts get-caller-identity --query Account --output text)
# Keep the account ID out of public GitHub Actions logs.
[ "${GITHUB_ACTIONS:-}" = "true" ] && echo "::add-mask::$account"
registry="$account.dkr.ecr.$region.amazonaws.com"
tag="$recipe-$(date +%Y%m%d%H%M%S)"
image="$registry/$name:$tag"
work=$(mktemp -d)
cleanup() {
    rm -rf "$work"
    aws lambda delete-function --function-name "$function" >/dev/null 2>&1 || true
    aws ecr batch-delete-image --repository-name "$name" --image-ids "imageTag=$tag" >/dev/null 2>&1 || true
}
trap cleanup EXIT

# Repository and role, shared by all recipes.
aws ecr describe-repositories --repository-names "$name" >/dev/null 2>&1 \
    || aws ecr create-repository --repository-name "$name" >/dev/null
if ! aws iam get-role --role-name "$name" >/dev/null 2>&1; then
    aws iam create-role --role-name "$name" --assume-role-policy-document \
        '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]}' \
        >/dev/null
    aws iam attach-role-policy --role-name "$name" \
        --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
    sleep 15  # a new role takes a few seconds before Lambda accepts it
fi

aws ecr get-login-password | docker login --username AWS --password-stdin "$registry" >/dev/null 2>&1
# Lambda rejects images that carry build attestations, which newer Docker
# versions add by default.
# A GITHUB_TOKEN, when set, is passed as a build secret for recipes that look
# releases up on the GitHub API (Camoufox); it never ends up in the image.
secret=()
[ -n "${GITHUB_TOKEN:-}" ] && secret=(--secret id=github_token,env=GITHUB_TOKEN)
if ! docker build --platform linux/amd64 --provenance=false --sbom=false "${secret[@]}" \
    -t "$name-$recipe:recipe" "$root/recipes/$recipe" >"$work/build.log" 2>&1; then
    tail -40 "$work/build.log"
    exit 1
fi
# The recipe's handler, wrapped by harness/probe.py, which logs what earlier
# calls left running and left in /tmp.
printf 'FROM %s\nCOPY probe.py /var/task/_probe.py\nCMD ["_probe.handler"]\n' "$name-$recipe:recipe" \
    | docker build --platform linux/amd64 --provenance=false --sbom=false -t "$image" -f - "$root/harness" \
    >"$work/probe-build.log" 2>&1 || { tail -20 "$work/probe-build.log"; exit 1; }
docker push -q "$image" >/dev/null

# A new function always starts on a fresh execution environment.
aws lambda delete-function --function-name "$function" >/dev/null 2>&1 || true
aws lambda create-function --function-name "$function" --package-type Image \
    --code "ImageUri=$image" --role "arn:aws:iam::$account:role/$name" \
    --memory-size 2048 --timeout 120 --architectures x86_64 >/dev/null
aws lambda wait function-active-v2 --function-name "$function"

status=0
for call in cold warm1 warm2 warm3 warm4 warm5; do
    aws lambda invoke --function-name "$function" --log-type Tail \
        --cli-binary-format raw-in-base64-out --payload "{\"url\": \"$url\"}" \
        --query LogResult --output text "$work/$call.json" | base64 -d > "$work/$call.log"
    echo "$recipe $call: $(cat "$work/$call.json")"
    grep -h '^PROBE ' "$work/$call.log" | sed "s/^PROBE /$recipe $call left before: /" || true
    grep -q '"errorMessage"' "$work/$call.json" && status=1
done

python3 - "$root" "$recipe" "$work" "$region" <<'EOF'
import datetime, json, pathlib, re, sys

root, recipe, work, region = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]), sys.argv[4]
recipe_dir = root / "recipes" / recipe
dockerfile = (recipe_dir / "Dockerfile").read_text()
browser = None
for name, pattern in [("Chrome", r"CHROME_VERSION=(\S+)"), ("Firefox", r"FIREFOX_VERSION=(\S+)")]:
    match = re.search(pattern, dockerfile)
    if match:
        browser = f"{name} {match.group(1)}"
        break
calls = []
reported = None
for call in ["cold", "warm1", "warm2", "warm3", "warm4", "warm5"]:
    response = json.loads((work / f"{call}.json").read_text())
    reported = reported or response.get("browser")
    report = (work / f"{call}.log").read_text()
    duration = re.search(r"\tDuration: ([\d.]+) ms", report)
    init = re.search(r"Init Duration: ([\d.]+) ms", report)
    memory = re.search(r"Max Memory Used: (\d+) MB", report)
    probe = re.search(r"^PROBE (\{.*\})$", report, re.M)
    calls.append({
        "call": call,
        "ok": "errorMessage" not in response,
        "duration_ms": float(duration.group(1)) if duration else None,
        "init_ms": float(init.group(1)) if init else None,
        "max_memory_mb": int(memory.group(1)) if memory else None,
        # What earlier calls left behind when this one started (harness/probe.py).
        "left_before": json.loads(probe.group(1)) if probe else None,
        "error": response.get("errorMessage"),
    })
result = {
    "recipe": recipe,
    "date": datetime.date.today().isoformat(),
    "region": region,
    "memory_mb": 2048,
    # A handler that reports its browser (Playwright pins its own) wins over the Dockerfile.
    "browser": reported or browser,
    "packages": [line for line in (recipe_dir / "requirements.txt").read_text().split() if "==" in line],
    "passed": all(c["ok"] for c in calls),
    "calls": calls,
}
out = root / "results" / f"{recipe}.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(result, indent=2) + "\n")
print(f"wrote {out.relative_to(root)}: {'passed' if result['passed'] else 'FAILED'}")
EOF

exit "$status"
