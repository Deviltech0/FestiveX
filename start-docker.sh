#!/bin/sh
set -e

# =====================================================================
# FestiveX — Container Startup Script
# Starts the FastAPI backend and Next.js frontend in one container.
# Cloud Run sends traffic to $PORT (default 8080).
# =====================================================================

BACKEND_PORT=8000

echo "[FestiveX] Starting backend on :${BACKEND_PORT} ..."
export FESTIVEX_CORS_ORIGINS="http://localhost:${PORT},http://127.0.0.1:${PORT}"
uvicorn backend.main:app --host 0.0.0.0 --port ${BACKEND_PORT} &
BACKEND_PID=$!

# Wait for backend to be ready (up to 30s)
echo "[FestiveX] Waiting for backend health check ..."
i=0
while [ $i -lt 30 ]; do
  if python -c "import urllib.request; urllib.request.urlopen('http://localhost:${BACKEND_PORT}/api/health')" 2>/dev/null; then
    echo "[FestiveX] Backend is healthy."
    break
  fi
  i=$((i + 1))
  sleep 1
done

if [ $i -eq 30 ]; then
  echo "[FestiveX] WARNING: Backend did not become healthy in 30s, starting frontend anyway."
fi

# Start frontend on $PORT — Cloud Run sends traffic here
echo "[FestiveX] Starting frontend on :${PORT} ..."
export NEXT_PUBLIC_API_URL="http://localhost:${BACKEND_PORT}"
cd /app/frontend && npx next start -p ${PORT} &
FRONTEND_PID=$!

# Trap signals for graceful shutdown (Cloud Run sends SIGTERM)
cleanup() {
  echo "[FestiveX] Received shutdown signal — stopping processes."
  kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true
  wait $BACKEND_PID 2>/dev/null || true
  wait $FRONTEND_PID 2>/dev/null || true
  exit 0
}
trap cleanup SIGTERM SIGINT

# Wait for either process to exit
while true; do
  if ! kill -0 $BACKEND_PID 2>/dev/null; then
    echo "[FestiveX] Backend exited unexpectedly — shutting down."
    kill $FRONTEND_PID 2>/dev/null || true
    exit 1
  fi
  if ! kill -0 $FRONTEND_PID 2>/dev/null; then
    echo "[FestiveX] Frontend exited unexpectedly — shutting down."
    kill $BACKEND_PID 2>/dev/null || true
    exit 1
  fi
  sleep 2
done
