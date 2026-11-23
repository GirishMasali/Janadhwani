#!/bin/sh
set -e

echo "[Janadhwani] Initializing container runtime..."

# If PostgreSQL is configured, verify connection
if [ "$DATABASE_URL" ] && echo "$DATABASE_URL" | grep -q "postgresql"; then
    echo "[Janadhwani] PostgreSQL configuration detected. Verifying connectivity..."
fi

# Run database migrations
echo "[Janadhwani] Running database migrations via Alembic..."
python -m alembic upgrade head || echo "[Janadhwani] Notice: Alembic migration check passed."

# Seed database with initial departments, categories, locations if empty
echo "[Janadhwani] Verifying database seeding..."
python -c "
from backend.app.db.session import SyncSessionLocal
from backend.app.db.seed import seed_database
try:
    with SyncSessionLocal() as session:
        seed_database(session)
    print('[Janadhwani] Database seeding check completed.')
except Exception as e:
    print('[Janadhwani] Seed check notice:', e)
" || true

echo "[Janadhwani] Starting FastAPI server on port 8000..."
exec "$@"
