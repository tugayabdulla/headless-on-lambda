FROM python:3.12-slim

WORKDIR /var/task
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Playwright's own Chromium build (the headless shell), pinned by the Playwright
# version. It is installed outside the home directory, which Lambda leaves unset.
# Playwright's bundled Node.js needs libatomic, which the slim image lacks.
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright
RUN apt-get update && apt-get install -y --no-install-recommends libatomic1 \
    && playwright install --with-deps --only-shell chromium \
    && rm -rf /var/lib/apt/lists/*

COPY handler.py .

ENTRYPOINT ["python", "-m", "awslambdaric"]
CMD ["handler.handler"]
