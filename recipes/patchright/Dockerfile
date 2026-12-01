FROM python:3.12-slim

WORKDIR /var/task
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Patchright's Chromium build, pinned by the Patchright
# version. It is installed outside the home directory, which Lambda leaves unset.
# Patchright's bundled Node.js needs libatomic, which the slim image lacks.
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright
RUN apt-get update && apt-get install -y --no-install-recommends libatomic1 \
    && patchright install --with-deps chromium \
    && rm -rf /var/lib/apt/lists/*

COPY handler.py .

ENTRYPOINT ["python", "-m", "awslambdaric"]
CMD ["handler.handler"]
