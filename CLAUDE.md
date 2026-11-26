# FinSight AI
## Overview
An AI-powered tool that finds and analyzes financial statements about a company. Phase 2 (REST API with hardcoded data, no database yet). Do not introduce AI components or later-phase features unless asked
## Tech stack
Installed: FastAPI, uvicorn, Python 3.13.3. Planned but not implemented: PostgreSQL, pgvector, OpenDART, LLM/RAG, AWS. Without it, Claude Code doesn't know these are coming, and with them listed as installed it might assume they already exist.
## Commands
Run from the project root:
```bash
source .venv/bin/activate
uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs
No test suite yet.
## Project layout
- `app/main.py` — FastAPI app; includes the API router
- `app/api/router.py` — APIRouter with prefix `/api/v1`; includes feature routers
- `app/api/v1/` — routers (HTTP layer), one file per domain (e.g. `companies.py`)
- `app/schemas/` — Pydantic models (e.g. `company.py`)
- `app/repositories/` — data access, one file per domain (e.g. `company_repository.py`); currently returns hardcoded data
- `app/core/` — configuration
- `app/services/` — planned, not yet present
- `tests/`, `alembic/` — present but not yet in use

## Architecture rules
- Layering: Router → Service → Repository → Database
- Routers handle HTTP only: read path/query parameters and request bodies, call the layer below, and convert the result into an HTTP response (status code + `response_model`). No business logic in routers.
- Services contain business logic: rules and decisions about the domain (e.g. deciding when stored financial data is stale and must be refreshed from OpenDART). Services know nothing about HTTP.
- Repositories handle data access only: the only layer that knows where and how data is stored (hardcoded lists now, PostgreSQL later). No business rules, no HTTP.
- Current shortcut: routers call repositories directly, skipping the service layer. Acceptable for now because there is no business logic yet; a service would only pass calls through.
- Introduce a service layer when a route needs logic beyond a single repository call (combining sources, applying rules, coordinating multiple repositories). Do not create pass-through services.
- Not-found handling: repositories return `None` when an item does not exist; the router checks for `None` and raises `HTTPException(status_code=404)`. Only routers raise `HTTPException`.

## Conventions
- Follow PEP 8; no spaces around `=` in keyword arguments
- Type hints on every function signature, including return types
- Files end with a newline
- Route function naming: `get_<item>` for one resource, `list_<items>` for collections
- Naming across layers: `companies.py` → `company_service.py` → `company_repository.py`
- Commit messages follow Conventional Commits (`feat:`, `fix:`, `chore:`), imperative mood