# syntax=docker/dockerfile:1.7
FROM python:3.12-slim

LABEL org.opencontainers.image.title="youtube-news-agent" \
      org.opencontainers.image.description="Periodic YouTube news agent: AI summary, daily digest, podcast and Telegram delivery." \
      org.opencontainers.image.source="https://github.com/fatihkavaslar-netizen/youtube-news-agent" \
      org.opencontainers.image.licenses="MIT" \
      org.opencontainers.image.authors="Fatih KAVASLAR" \
      org.opencontainers.image.version="1.0.0"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Minimal runtime dependencies. tini handles SIGTERM/SIGINT correctly so that
# Docker stop/restart and host-side schedulers (cron, systemd timer) work as
# expected. ffmpeg is intentionally NOT installed: edge-tts streams MP3 directly.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
        tini \
        curl \
    && rm -rf /var/lib/apt/lists/*

# Non-root user (UID 1000) to match common host UIDs and avoid root-owned files
# in the bind-mounted ./data, ./output and ./logs directories.
RUN groupadd --system --gid 1000 appuser \
    && useradd --system --uid 1000 --gid appuser --create-home --home-dir /home/appuser appuser

WORKDIR /app

# Install dependencies first to maximise layer cache hits on incremental rebuilds.
COPY --chown=appuser:appuser requirements.txt /app/requirements.txt
RUN pip install --upgrade pip wheel setuptools \
    && pip install -r /app/requirements.txt

# Application code.
COPY --chown=appuser:appuser main.py /app/main.py
COPY --chown=appuser:appuser src /app/src
COPY --chown=appuser:appuser config.example.yaml /app/config.example.yaml

# Pre-create writable directories so that bind mounts and runtime writes never
# fall back to root-owned paths.
RUN mkdir -p /app/output /app/logs /app/data \
    && chown -R appuser:appuser /app

USER appuser

# Lightweight liveness check: validates config, dependencies and DB writability
# without contacting any external service.
HEALTHCHECK --interval=1h --timeout=30s --start-period=10s --retries=2 \
    CMD ["python", "main.py", "--check"]

ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["python", "main.py"]
