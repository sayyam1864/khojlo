"""Vercel entry point: serves the FastAPI app in backend/ for every /api/* request."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

# Defaults for this kind of hosting; a variable set in the Vercel project wins.
for name, value in {
    "ENVIRONMENT": "production",
    "TRUST_PROXY_HEADERS": "true",
    # Many small instances share the database, so each one holds few connections.
    "DB_POOL_SIZE": "3",
    "DB_MAX_OVERFLOW": "5",
    # The check would run on every cold start.
    "SCHEMA_CHECK_ON_STARTUP": "false",
}.items():
    os.environ.setdefault(name, value)

from app.core.config import check_secret_key, settings  # noqa: E402
from app.main import app  # noqa: E402, F401

check_secret_key(settings)
