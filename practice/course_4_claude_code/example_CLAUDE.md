# Acme Customer Portal API

## What This Is
A REST API for managing B2B customer subscriptions and billing. Built with FastAPI and PostgreSQL.
Deployed on AWS ECS. Handles ~50k API calls/day across ~1,200 active customer accounts.

## Tech Stack
- **Python 3.12**
- **FastAPI** (async, all endpoints use async/await)
- **SQLAlchemy 2.0** (async ORM with asyncpg driver)
- **Alembic** (database migrations)
- **Pydantic v2** (request/response schemas)
- **pytest + pytest-asyncio** (all tests are async)
- **Docker + AWS ECS** (deployment)
- **Redis** (caching and rate limiting)

## Project Structure
```
src/
├── api/           # Route handlers — thin layer only, no business logic here
│   ├── customers.py
│   ├── subscriptions.py
│   └── billing.py
├── services/      # All business logic lives here
│   ├── customer_service.py
│   ├── subscription_service.py
│   └── billing_service.py
├── models/        # SQLAlchemy ORM models
├── schemas/       # Pydantic schemas (request/response shapes)
├── repositories/  # Database query layer — services call these, not SQLAlchemy directly
└── main.py        # FastAPI app setup
tests/             # Mirrors src/ structure exactly
```

## Coding Conventions
- All endpoints return `{"data": ..., "error": null}` on success, or `{"data": null, "error": "message"}` on failure
- Use snake_case for all Python identifiers
- Every new service method MUST have a unit test in `tests/services/`
- Route handlers should only: validate input, call service, return response — no logic
- Database access only through repository layer — never call SQLAlchemy from a service directly
- Use `async def` everywhere — no synchronous code in request path
- Never commit secrets — use environment variables via python-dotenv

## Common Commands
```bash
# Start development server
uvicorn src.main:app --reload --port 8000

# Run all tests
pytest tests/ -v

# Run tests with coverage
pytest tests/ --cov=src --cov-report=term-missing

# Create a new migration
alembic revision --autogenerate -m "describe the change"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# Lint
ruff check src/ tests/

# Format
black src/ tests/
```

## What NOT To Do
- Don't put business logic in route handlers (it belongs in services)
- Don't call the database directly from services (use repositories)
- Don't use synchronous SQLAlchemy — we're on the async driver
- Don't commit directly to main — always use a feature branch
- Don't hardcode any environment-specific values (URLs, credentials, timeouts)
- Don't add `print()` statements — use the logger (`from src.core.logging import logger`)

## MCP Servers Configured
- `db-tools` — query the local development database, browse schema
- `github-tools` — create PRs, check CI status
