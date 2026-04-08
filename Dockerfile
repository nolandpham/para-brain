# syntax=docker/dockerfile:1

FROM python:3.12-slim AS base
WORKDIR /app
COPY requirements.txt .

# ── development ──────────────────────────────────────────────────────────────
FROM base AS development
RUN pip install --no-cache-dir -r requirements.txt watchdog
COPY . .
ENV APP_ENV=development
EXPOSE 8000 5000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:${MCP_PORT:-8000}/health || exit 1
CMD ["python", "-m", "mcp_server.server"]

# ── production ───────────────────────────────────────────────────────────────
FROM base AS production
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV APP_ENV=production
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:${MCP_PORT:-8000}/health || exit 1
CMD ["python", "-m", "mcp_server.server"]
