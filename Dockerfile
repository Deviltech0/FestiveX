# =====================================================================
# FestiveX — Cloud Run Dockerfile (single-service deployment)
#
# Builds BOTH the Python backend (FastAPI/Uvicorn) and the Next.js
# frontend into one container.
#
# Build:   docker build -t festivex .
# Run:     docker run -p 8080:8080 -e GOOGLE_API_KEY=<key> festivex
#
# Cloud Run injects PORT (defaults to 8080).
# =====================================================================

# ---------- Stage 1: Frontend build -----------------------------------
FROM node:20-alpine AS frontend-builder
WORKDIR /app/frontend

COPY frontend/package.json frontend/package-lock.json* ./
RUN npm ci --prefer-offline || npm install

COPY frontend/ ./

ARG NEXT_PUBLIC_API_URL=""
ARG NEXT_PUBLIC_WS_URL=""
ARG NEXT_PUBLIC_GOOGLE_MAPS_API_KEY=""
ENV NEXT_PUBLIC_API_URL=${NEXT_PUBLIC_API_URL}
ENV NEXT_PUBLIC_WS_URL=${NEXT_PUBLIC_WS_URL}
ENV NEXT_PUBLIC_GOOGLE_MAPS_API_KEY=${NEXT_PUBLIC_GOOGLE_MAPS_API_KEY}

RUN npm run build

# ---------- Stage 2: Final runtime image ------------------------------
FROM python:3.11-slim

# Install Node.js 20 for `next start`
RUN apt-get update && \
    apt-get install -y --no-install-recommends curl ca-certificates && \
    curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && \
    apt-get install -y --no-install-recommends nodejs && \
    apt-get purge -y curl && \
    apt-get autoremove -y && \
    rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Python dependencies
COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Application code
COPY backend/ ./backend/
COPY pyproject.toml ./pyproject.toml

# Frontend build output
COPY --from=frontend-builder /app/frontend/.next          ./frontend/.next
COPY --from=frontend-builder /app/frontend/node_modules    ./frontend/node_modules
COPY --from=frontend-builder /app/frontend/package.json    ./frontend/package.json
COPY --from=frontend-builder /app/frontend/public          ./frontend/public
COPY --from=frontend-builder /app/frontend/next.config.mjs ./frontend/next.config.mjs

# Default environment
ENV FESTIVEX_DEMO_MODE=1 \
    FESTIVEX_LOG_LEVEL=INFO \
    FESTIVEX_DISABLE_METRICS=1 \
    FESTIVEX_DISABLE_BIGQUERY=1 \
    PORT=8080

EXPOSE 8080

# Single-line startup: backend in background, frontend in foreground on $PORT.
# Frontend runs in foreground so Cloud Run sees it listening immediately.
# The `next start` binary is at node_modules/next/dist/bin/next (JS file).
CMD sh -c '\
  export FESTIVEX_CORS_ORIGINS="http://localhost:${PORT},http://127.0.0.1:${PORT}" && \
  export NEXT_PUBLIC_API_URL="http://localhost:8000" && \
  uvicorn backend.main:app --host 0.0.0.0 --port 8000 & \
  cd /app/frontend && \
  node node_modules/next/dist/bin/next start -p ${PORT}'
