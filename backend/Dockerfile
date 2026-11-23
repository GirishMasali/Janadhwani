# ==============================================================================
# JANADHWANI Backend Multi-Stage Dockerfile
# Python 3.10-slim base with non-root security, ML models, and Alembic migrations
# ==============================================================================
FROM python:3.10-slim AS builder

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --user --no-warn-script-location -r requirements.txt

# Final production runner stage
FROM python:3.10-slim AS runner

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH=/home/janadhwani/.local/bin:$PATH \
    PYTHONPATH=/app \
    HF_HUB_OFFLINE=1 \
    TRANSFORMERS_OFFLINE=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -m -u 1000 -s /bin/bash janadhwani

# Copy installed python wheels from builder
COPY --from=builder /root/.local /home/janadhwani/.local

# Copy application source code, ML models, and Alembic migrations
COPY --chown=janadhwani:janadhwani backend /app/backend
COPY --chown=janadhwani:janadhwani ml /app/ml
COPY --chown=janadhwani:janadhwani alembic /app/alembic
COPY --chown=janadhwani:janadhwani alembic.ini /app/alembic.ini
COPY --chown=janadhwani:janadhwani data /app/data
COPY --chown=janadhwani:janadhwani docker-entrypoint.sh /app/docker-entrypoint.sh

RUN chmod +x /app/docker-entrypoint.sh && chown -R janadhwani:janadhwani /app

USER janadhwani

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8000/api/health || exit 1

ENTRYPOINT ["/app/docker-entrypoint.sh"]
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
