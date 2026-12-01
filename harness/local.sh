#!/usr/bin/env bash
# Build a recipe and invoke it twice (cold, then warm) through the Lambda
# Runtime Interface Emulator, in a container restricted like Lambda: read-only
# filesystem except a 512 MB /tmp, no shared memory, a non-root user, no
# capabilities and no HOME. Exits non-zero if an invocation fails.
#
# usage: harness/local.sh RECIPE [URL]
#
# What this cannot reproduce: Lambda's Firecracker sandbox (the zygote crash),
# freezing between invocations and slow image loading after a deploy. Only
# harness/aws.sh catches those.

set -euo pipefail

recipe=${1:?usage: harness/local.sh RECIPE [URL]}
url=${2:-https://example.com}
root=$(cd "$(dirname "$0")/.." && pwd)
image="headless-on-lambda-$recipe"
container="$image-local"
rie="$root/.cache/aws-lambda-rie"
port=${PORT:-9300}

if [ ! -x "$rie" ]; then
    mkdir -p "$(dirname "$rie")"
    curl -sSfL --retry 5 --retry-all-errors --retry-delay 2 -o "$rie" \
        https://github.com/aws/aws-lambda-runtime-interface-emulator/releases/latest/download/aws-lambda-rie
    chmod +x "$rie"
fi

# A GITHUB_TOKEN, when set, is passed as a build secret (see harness/aws.sh).
secret=()
[ -n "${GITHUB_TOKEN:-}" ] && secret=(--secret id=github_token,env=GITHUB_TOKEN)
build_log=$(mktemp)
if ! docker build "${secret[@]}" -t "$image" "$root/recipes/$recipe" >"$build_log" 2>&1; then
    tail -40 "$build_log"
    exit 1
fi
rm -f "$build_log"

docker rm -f "$container" >/dev/null 2>&1 || true
trap 'docker rm -f "$container" >/dev/null 2>&1 || true' EXIT

docker run -d --name "$container" -p "127.0.0.1:$port:8080" \
    --read-only --tmpfs /tmp:rw,exec,size=512m --shm-size=1m \
    --user 993:990 --cap-drop=ALL --security-opt no-new-privileges \
    --memory=2048m --cpus=1 \
    -e AWS_LAMBDA_FUNCTION_TIMEOUT=60 \
    -v "$rie:/aws-lambda-rie:ro" \
    --entrypoint /usr/bin/env "$image" -u HOME /aws-lambda-rie python -m awslambdaric handler.handler \
    >/dev/null

for _ in $(seq 1 50); do
    curl -s -o /dev/null "http://127.0.0.1:$port/" && break
    sleep 0.2
done

status=0
for call in cold warm; do
    response=$(curl -sS --max-time 90 -X POST \
        "http://127.0.0.1:$port/2015-03-31/functions/function/invocations" \
        -d "{\"url\": \"$url\"}")
    echo "$recipe $call: $response"
    if echo "$response" | grep -q '"errorMessage"'; then
        status=1
    fi
done

if [ "$status" -ne 0 ]; then
    echo "--- container log ---"
    docker logs "$container" 2>&1 | tail -40
fi
exit "$status"
