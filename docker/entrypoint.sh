#!/bin/sh
# entrypoint.sh — Container startup script
#
# Runs Alembic migrations first, then starts Gunicorn.
# Using an entrypoint (rather than baking migrations into the image build)
# ensures the DB is ready before the app accepts traffic.

set -e

# Ensure project root is in Python path for Alembic/Gunicorn
export PYTHONPATH=$PYTHONPATH:/app

echo "==> Running database migrations..."
alembic upgrade head

echo "==> Starting application..."
exec gunicorn \
    -k uvicorn.workers.UvicornWorker \
    app.main:app \
    --bind 0.0.0.0:8000 \
    --workers 4 \
    --timeout 120 \
    --access-logfile - \
    --error-logfile -
