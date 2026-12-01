FROM python:3.12-slim

WORKDIR /var/task
COPY requirements.txt .
# Playwright's bundled Node.js, which Camoufox drives the browser through,
# needs libatomic, which the slim image lacks.
RUN apt-get update && apt-get install -y --no-install-recommends libatomic1 \
    && pip install --no-cache-dir -r requirements.txt \
    && playwright install-deps firefox \
    && rm -rf /var/lib/apt/lists/*

# The Camoufox browser, pinned. Most of its 2.4 GB are the fonts it uses to
# match the operating system it pretends to run on.
ARG CAMOUFOX_VERSION=official/158.0.1-beta.41

# Camoufox downloads its browser into the user's cache directory. Fetch it at
# build time into a fixed place, and point Camoufox at it, since Lambda has no
# home directory and the image is read-only. The fetch looks the release up on
# the GitHub API; an optional github_token build secret avoids its rate limit.
# The lookup sometimes gets an empty reply, so it is tried up to three times.
RUN --mount=type=secret,id=github_token,required=false \
    export HOME=/opt/camoufox-home GITHUB_TOKEN="$(cat /run/secrets/github_token 2>/dev/null)" \
    && for attempt in 1 2 3; do camoufox fetch "${CAMOUFOX_VERSION}" && break; \
         [ "$attempt" = 3 ] && exit 1; sleep 10; done \
    && ln -s "$(dirname "$(find /opt/camoufox-home -name camoufox-bin | head -1)")" /opt/camoufox
ENV CAMOUFOX_EXECUTABLE_PATH=/opt/camoufox/camoufox-bin

COPY handler.py .

ENTRYPOINT ["python", "-m", "awslambdaric"]
CMD ["handler.handler"]
