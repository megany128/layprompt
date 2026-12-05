# Sandbox for Plain Ask: Node, headless Chromium and common fonts. The agent works in /workspace.
FROM mcr.microsoft.com/playwright:v1.65.2-noble
RUN apt-get update && apt-get install -y --no-install-recommends git ripgrep curl ca-certificates python3 python3-pip python3-venv \
      fonts-liberation fonts-dejavu-core fonts-noto-color-emoji && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /opt/grader && cd /opt/grader && npm init -y >/dev/null && npm install --no-audit --no-fund playwright@1.65.2
WORKDIR /workspace
