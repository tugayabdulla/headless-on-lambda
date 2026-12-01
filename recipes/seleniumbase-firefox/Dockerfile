FROM python:3.12-slim

# Firefox and geckodriver, pinned. The results table reports the Firefox version.
# SeleniumBase does not pass binary_location to Firefox, so Firefox goes on the
# PATH, where Selenium finds it instead of downloading one at run time.
ARG FIREFOX_VERSION=161.0
ARG GECKODRIVER_VERSION=0.37.1

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl xz-utils ca-certificates fonts-liberation \
       libasound2 libdbus-glib-1-2 libgtk-3-0 libx11-xcb1 libxt6 libxtst6 \
    && curl -sSfL "https://ftp.mozilla.org/pub/firefox/releases/${FIREFOX_VERSION}/linux-x86_64/en-US/firefox-${FIREFOX_VERSION}.tar.xz" \
       | tar -xJ -C /opt \
    && curl -sSfL "https://github.com/mozilla/geckodriver/releases/download/v${GECKODRIVER_VERSION}/geckodriver-v${GECKODRIVER_VERSION}-linux64.tar.gz" \
       | tar -xz -C /usr/local/bin \
    && ln -s /opt/firefox/firefox /usr/local/bin/firefox \
    && apt-get purge -y curl xz-utils && apt-get autoremove -y \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /var/task
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY handler.py .

ENTRYPOINT ["python", "-m", "awslambdaric"]
CMD ["handler.handler"]
