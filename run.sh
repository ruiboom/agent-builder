#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

export PATH="$HOME/.local/bin:/opt/homebrew/opt/postgresql@17/bin:$PATH"

# Load .env if it exists
if [ -f .env ]; then
  set -a
  source .env
  set +a
fi

# Default DATABASE_URL if not set
export DATABASE_URL="${DATABASE_URL:-postgresql://localhost:5432/ruiboom}"

echo "==> Ensuring database exists..."
createdb ruiboom 2>/dev/null || true

echo "==> Enabling pgvector extension..."
psql -d ruiboom -c "CREATE EXTENSION IF NOT EXISTS vector;" 2>/dev/null || true

echo "==> Installing Python dependencies..."
uv sync --extra dev

echo "==> Installing frontend dependencies..."
(cd "$DIR/scripts/ui" && npm install --silent)

echo "==> Running database migrations..."
uv run alembic upgrade head

echo "==> Starting API server (port 8000)..."
uv run uvicorn scripts.api.main:create_app --factory --reload --port 8000 &
API_PID=$!

echo "==> Starting frontend dev server (port 5173)..."
(cd "$DIR/scripts/ui" && exec npm run dev) &
UI_PID=$!

cleanup() {
  echo ""
  echo "==> Shutting down..."
  kill $API_PID $UI_PID 2>/dev/null
  wait $API_PID $UI_PID 2>/dev/null
  echo "Done."
}
trap cleanup INT TERM

echo ""
echo "========================================="
echo "  API:      http://localhost:8000"
echo "  API docs: http://localhost:8000/docs"
echo "  Frontend: http://localhost:5173"
echo "========================================="
echo "Press Ctrl+C to stop both servers."
echo ""

wait
