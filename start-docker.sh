#!/bin/sh
set -e

# =====================================================================
# FestiveX — Container Startup Script
# Starts the FastAPI backend and Next.js frontend in one container.
# Cloud Run sends traffic to $PORT (default 8080).
# =====================================================================

BACKEND_PORT=8000
PORT="${PORT:-8080}"

echo "[FestiveX] PORT=${PORT}, BACKEND_PORT=${BACKEND_PORT}"

# Set CORS to allow frontend->backend calls inside the container
export FESTIVEX_CORS_ORIGINS="http://localhost:${PORT},http://127.0.0.1:${PORT}"

# Start backend on internal port
echo "[FestiveX] Starting backend on :${BACKEND_PORT} ..."
uvicorn backend.main:app --host 0.0.0.0 --port ${BACKEND_PORT} &
BACKEND_PID=$!

# Wait for backend to be ready (up to 60s)
echo "[FestiveX] Waiting for backend health check ..."
i=0
while [ $i -lt 60 ]; do
  if python -c "import urllib.request; urllib.request.urlopen('http://localhost:${BACKEND_PORT}/api/health')" 2>/dev/null; then
    echo "[FestiveX] Backend is healthy after ${i}s."
    break
  fi
  i=$((i + 1))
  sleep 1
done

if [ $i -eq 60 ]; then
  echo "[FestiveX] WARNING: Backend did not respond in 60s, starting frontend anyway."
fi

# Start frontend on $PORT — this is where Cloud Run sends traffic
echo "[FestiveX] Starting frontend on :${PORT} ..."
export NEXT_PUBLIC_API_URL="http://localhost:${BACKEND_PORT}"
cd /app/frontend
node node_modules/.bin/next start -p ${PORT} &
FRONTEND_PID=$!

# Trap SIGTERM (Cloud Run sends this on scale-down)
cleanup() {
  echo "[FestiveX] Shutting down ..."
  kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true
  wait $BACKEND_PID 2>/dev/null || true
  wait $FRONTEND_PID 2>/dev/null || true
  exit 0
}
trap cleanup SIGTERM SIGINT

# Monitor both processes
while true; do
  if ! kill -0 $BACKEND_PID 2>/dev/null; then
    echo "[FestiveX] Backend exited — shutting down."
    kill $FRONTEND_PID 2>/dev/null || true
    exit 1
  fi
  if ! kill -0 $FRONTEND_PID 2>/dev/null; then
    echo "[FestiveX] Frontend exited — shutting down."
    kill $BACKEND_PID 2>/dev/null || true
    exit 1
  fi
  sleep 2
done
