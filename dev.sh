#!/usr/bin/env bash
set -e

# ── Paths ────────────────────────────────────────────────────────────
export PATH="$HOME/.local/bin:/opt/homebrew/opt/postgresql@17/bin:$PATH"
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_DIR"

# ── Pre-flight checks ───────────────────────────────────────────────
echo "==> Checking prerequisites..."

# .env must exist
if [ ! -f .env ]; then
  echo "ERROR: .env file not found. Copy .env.example and fill in your keys:"
  echo "  cp .env.example .env"
  exit 1
fi

# ANTHROPIC_API_KEY must be set
source .env
if [ -z "$ANTHROPIC_API_KEY" ]; then
  echo "ERROR: ANTHROPIC_API_KEY is not set in .env"
  exit 1
fi

# PostgreSQL must be running
if ! pg_isready -q 2>/dev/null; then
  echo "ERROR: PostgreSQL is not running. Start it with:"
  echo "  brew services start postgresql@17"
  exit 1
fi

echo "==> All checks passed."

# ── Install dependencies ─────────────────────────────────────────────
echo "==> Installing Python dependencies..."
uv sync

echo "==> Installing frontend dependencies..."
cd scripts/ui && npm install --silent && cd "$PROJECT_DIR"

# ── Run migrations ───────────────────────────────────────────────────
echo "==> Running database migrations..."
uv run alembic upgrade head

# ── Start servers ────────────────────────────────────────────────────
echo ""
echo "==> Starting API server (port 8000)..."
echo "==> Starting UI server  (port 5173)..."
echo ""
echo "    Open http://localhost:5173 in your browser."
echo "    Press Ctrl+C to stop both servers."
echo ""

# Run API and UI in parallel, kill both on Ctrl+C
trap 'kill 0; exit 0' SIGINT SIGTERM

uv run uvicorn scripts.api.main:create_app \
  --factory --reload --port 8000 --env-file .env &

cd scripts/ui && npm run dev &

wait
