# Ref: specs/004-k8s-containerization/plan.md — Backend Dockerfile
# Multi-stage build for FastAPI backend with MCP server subprocess

# Stage 1: Builder — install dependencies into a virtual environment
FROM python:3.13.2-slim AS builder

WORKDIR /app

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Stage 2: Runtime — minimal image with only runtime artifacts
FROM python:3.13.2-slim AS runtime

# Install curl for Docker HEALTHCHECK
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

# Layout: /project/backend/src/... mirrors the repo so `from backend.src.*` imports resolve
WORKDIR /project/backend

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy application source (includes MCP server module at src/mcp/)
COPY src/ ./src/
COPY pyproject.toml ./

# Create non-root user
RUN groupadd --gid 1001 appuser && \
    useradd --uid 1001 --gid appuser --shell /bin/bash --create-home appuser && \
    chown -R appuser:appuser /project
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["python", "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
