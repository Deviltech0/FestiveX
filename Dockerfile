# =====================================================================
# FestiveX — Cloud Run Dockerfile (single-service deployment)
#
# Builds BOTH the Python backend (FastAPI/Uvicorn) and the Next.js
# frontend into one container. A startup script launches both
# processes, with the frontend proxying /api/* and /ws to the backend.
#
# Build:
#   docker build -t festivex .
#
# Run locally:
#   docker run -p 8080:8080 \
#     -e GOOGLE_API_KEY=<key> \
#     -e FESTIVEX_DEMO_MODE=1 \
#     festivex
#
# Cloud Run will inject PORT automatically (defaults to 8080).
# =====================================================================

# ---------- Stage 1: Frontend build -----------------------------------
FROM node:20-alpine AS frontend-builder
WORKDIR /app/frontend

COPY frontend/package.json frontend/package-lock.json* ./
RUN npm ci --prefer-offline || npm install

COPY frontend/ ./

# NEXT_PUBLIC_* are baked in at build time.
ARG NEXT_PUBLIC_API_URL=""
ARG NEXT_PUBLIC_WS_URL=""
ARG NEXT_PUBLIC_GOOGLE_MAPS_API_KEY=""
ENV NEXT_PUBLIC_API_URL=${NEXT_PUBLIC_API_URL}
ENV NEXT_PUBLIC_WS_URL=${NEXT_PUBLIC_WS_URL}
ENV NEXT_PUBLIC_GOOGLE_MAPS_API_KEY=${NEXT_PUBLIC_GOOGLE_MAPS_API_KEY}

RUN npm run build

# ---------- Stage 2: Final runtime image ------------------------------
FROM python:3.11-slim

# Install Node.js 20 (needed to run `next start`)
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

# ── Python dependencies ──
COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# ── Application code ──
COPY backend/ ./backend/
COPY pyproject.toml ./pyproject.toml

# ── Frontend build output ──
COPY --from=frontend-builder /app/frontend/.next          ./frontend/.next
COPY --from=frontend-builder /app/frontend/node_modules    ./frontend/node_modules
COPY --from=frontend-builder /app/frontend/package.json    ./frontend/package.json
COPY --from=frontend-builder /app/frontend/public          ./frontend/public
COPY --from=frontend-builder /app/frontend/next.config.mjs ./frontend/next.config.mjs

# ── Default environment ──
ENV FESTIVEX_DEMO_MODE=1 \
    FESTIVEX_LOG_LEVEL=INFO \
    FESTIVEX_DISABLE_METRICS=1 \
    FESTIVEX_DISABLE_BIGQUERY=1

# Cloud Run injects PORT (default 8080). We run:
#   - Backend on 8000 (internal)
#   - Frontend on $PORT (external), proxying /api/* -> backend via next.config.mjs
ENV PORT=8080

# ── Startup script ──
# IMPORTANT: strip Windows CRLF line endings so /bin/sh doesn't choke
COPY start-docker.sh /app/start-docker.sh
RUN sed -i 's/\r$//' /app/start-docker.sh && chmod +x /app/start-docker.sh

EXPOSE 8080
CMD ["/app/start-docker.sh"]
