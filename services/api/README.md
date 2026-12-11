# CircuitPlan API — Backend

FastAPI backend foundation for Phase 2 of CircuitPlan.

## Structure

```
services/api/
├── src/api/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── core/
│   │   ├── config.py        # Pydantic settings
│   │   └── error.py         # Structured error responses
│   ├── db/
│   │   ├── base.py          # SQLAlchemy 2 declarative base
│   │   └── session.py       # Database session management
│   ├── api/
│   │   ├── deps.py          # API dependencies
│   │   ├── router.py        # API router
│   │   └── endpoints/
│   │       ├── health.py    # /health endpoint
│   │       └── ready.py     # /ready endpoint
├── alembic/
│   ├── env.py               # Alembic environment
│   ├── script.py.mako       # Migration template
│   └── versions/
│       └── 0001_baseline.py # Explicit baseline revision
├── alembic.ini              # Alembic configuration
├── pyproject.toml           # Project metadata and dependencies
├── uv.lock                  # Locked dependency versions
├── .env.example             # Environment variable example
├── tests/
│   ├── conftest.py          # Pytest fixtures
│   ├── test_health.py       # Health endpoint tests
│   └── test_ready.py        # Readiness endpoint tests
└── README.md                # This file
```

## Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | API process health (no dependencies) |
| `/ready` | GET | Dependency readiness (includes PostgreSQL) |

## Setup

```bash
cd services/api

# Install dependencies
uv sync

# Run the server
uv run uvicorn api.main:app --reload

# Or use the project script
uv run api
```

## Testing

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=api
```

## Static Checks

```bash
# Lint
uv run ruff check .

# Format check
uv run ruff format --check .

# Type check
uv run mypy src/
```

## Database Migrations

```bash
# Create a new migration
uv run alembic revision --autogenerate -m "description"

# Apply migrations
uv run alembic upgrade head

# Check current revision
uv run alembic current
```

## Environment Variables

Copy `.env.example` to `.env` and adjust values:

```bash
cp .env.example .env
```

Never commit `.env` to version control.