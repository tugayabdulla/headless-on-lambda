FROM python:3.12-slim

# Chrome for Testing, pinned. Its version is the one the results table reports.
ARG CHROME_VERSION=158.0.8127.36

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl unzip ca-certificates fonts-liberation \
       libasound2 libatk-bridge2.0-0 libatk1.0-0 libatspi2.0-0 libcairo2 libcups2 libdbus-1-3 \
       libdrm2 libgbm1 libgtk-3-0 libnspr4 libnss3 libpango-1.0-0 libxcomposite1 libxdamage1 \
       libxfixes3 libxkbcommon0 libxrandr2 \
    && curl -sSfL -o /tmp/chrome.zip \
       "https://storage.googleapis.com/chrome-for-testing-public/${CHROME_VERSION}/linux64/chrome-linux64.zip" \
    && unzip -q /tmp/chrome.zip -d /opt \
    && rm /tmp/chrome.zip \
    && apt-get purge -y curl unzip && apt-get autoremove -y \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /var/task
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# SeleniumBase keeps its drivers inside its own package, which is read-only on
# Lambda, so the chromedriver matching Chrome is downloaded at build time.
RUN sbase get chromedriver ${CHROME_VERSION}
# UC Mode writes a patched copy of that driver (uc_driver) to the same folder the
# first time it starts, so start it once here.
RUN cd /tmp && python -c "from seleniumbase import Driver; Driver(uc=True, headless=True, binary_location='/opt/chrome-linux64/chrome', chromium_arg='--no-sandbox').quit()" \
    && rm -rf /tmp/downloaded_files
COPY handler.py .

ENTRYPOINT ["python", "-m", "awslambdaric"]
CMD ["handler.handler"]
