FROM python:3.12-slim-bookworm
RUN pip install --no-cache-dir mcp==1.30.0 httpx==0.28.1 \
    && useradd --create-home --uid 1001 --shell /bin/bash agent \
    && mkdir -p /app/output /workspace-share \
    && chown -R 1001:1001 /app /workspace-share
WORKDIR /app
