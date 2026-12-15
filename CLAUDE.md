# FinSight AI
## Overview
An AI-powered tool that finds and analyzes financial statements about a company. Phase 4 (real OpenDART data in PostgreSQL) is done; Phase 5 (AI analysis) is next and not started. Do not introduce AI components or later-phase features unless asked
## Roadmap
1. Project setup — done
2. REST API with hardcoded data — done (`GET /companies`, `GET /companies/{corp_code}`, `GET /companies/{corp_code}/financial-statements`, `GET /companies/{corp_code}/financial-statements/{year}`, optional `?year=` filter on the list route). Exit criteria met: every route has passing tests (so Phase 3's repository swap can be verified)
3. Database — done: PostgreSQL with Alembic migrations; only the repositories changed (engine and session factory, ORM models, first migration creating `companies` and `financial_statements`, repositories query the database, one session per request via `Depends(get_db)`). Exit criteria met: all route tests pass against the `finsight_test` database
4. Real data — done: fetch financial statements from OpenDART into the database. Exit criteria met: all tests pass (including company ingestion); financial statements attempted for all 4,025 listed companies for 2023–2025 (run of 2026-12-15, consolidated statements only: 12,075 attempted, 6,135 loaded (50.8%), 5,937 skipped, 3 failed (TLS handshake timeouts), 0 unexpected errors, 34 min 25 s; 2,245 companies have at least one year). Coverage went from 8% to 50.8% after reading `CIS` as well as `IS`. Known gaps, deferred: no OFS fallback for companies without usable consolidated statements (planned with an `fs_div` column), non-standard account codes (`-표준계정코드 미사용-`, `dart_...`) and filings without an `ifrs-full_ProfitLoss` row are skipped, failed company-years are only retried by re-running everything, no test covers the client's parsing or the `except Exception` branch, and upserts never delete rows that a later run skips
5. AI analysis — LLM/RAG over financial documents with pgvector
6. Deployment — Docker and AWS
## Tech stack
Installed: FastAPI, uvicorn, pytest, httpx2 (for FastAPI's `TestClient` and the OpenDART client), python-dotenv, SQLAlchemy 2.x, psycopg 3 (`psycopg[binary]`), Alembic, PostgreSQL (Postgres.app on macOS, PostgreSQL 16 from apt on WSL/Ubuntu; databases `finsight` and `finsight_test`), Python 3.13. Dependencies are pinned in `requirements.txt` (regenerate with `pip freeze > requirements.txt` after installing or removing a package). Database URLs and `OPENDART_API_KEY` come from `.env` (gitignored; keys listed in `.env.example`). OpenDART: client, ingestion service and scripts implemented. Run `python -m scripts.ingest_companies` first (one API call; loads the listed companies, about 4,000, into `companies`), then `python -m scripts.ingest_financial_data` (loads the years listed in `main()` for every company in `companies`). Planned but not implemented: pgvector, LLM/RAG, AWS.
## Setup on a new machine
- Create the venv with `python3.13 -m venv .venv` (on Ubuntu/WSL the system `python3` is 3.12), then `pip install -r requirements.txt`
- WSL/Ubuntu: `sudo apt-get install postgresql`, then `sudo -u postgres createuser --createdb $USER`, `createdb finsight`, `createdb finsight_test`. `sudo` needs a real terminal (it fails under Claude Code's `!` prefix)
- Copy `.env.example` to `.env`. On WSL use socket URLs with no password (`postgresql+psycopg:///finsight`, `postgresql+psycopg:///finsight_test`); the app connects as the Linux user
- Run `alembic upgrade head`, then the tests
- To load real data: `python -m scripts.ingest_companies`, then `python -m scripts.ingest_financial_data`

## Commands
Run from the project root:
```bash
source .venv/bin/activate
uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs

Run tests (use `python -m pytest`, not `pytest`, so `app` is importable from the project root):
```bash
python -m pytest -v
```

Database migrations (read every generated migration before applying it):
```bash
alembic revision --autogenerate -m "<description>"
alembic upgrade head
```
## Project layout
- `app/main.py` — FastAPI app; includes the API router
- `app/api/router.py` — APIRouter with prefix `/api/v1`; includes feature routers
- `app/api/v1/` — routers (HTTP layer), one file per domain (e.g. `companies.py`, `financial_statements.py`)
- `app/schemas/` — Pydantic models (e.g. `company.py`, `financial_statement.py`)
- `app/services/` — business logic, one file per domain, only where needed (e.g. `financial_statement_service.py`)
- `app/repositories/` — data access, one file per domain (e.g. `company_repository.py`); query PostgreSQL through SQLAlchemy and return Pydantic schemas, never ORM objects; writes take a Pydantic schema and never commit (the service owns the transaction), e.g. `upsert_financial_statement` (`INSERT ... ON CONFLICT (corp_code, year) DO UPDATE`, so re-running ingestion is idempotent) and `upsert_companies` (one multi-row `INSERT ... ON CONFLICT (corp_code) DO UPDATE` of `corp_name` and `stock_code`; an empty list is a no-op)
- `app/core/` — shared cross-layer code: configuration (`config.py`, reads `.env`), engine, session factory and the `get_db` request dependency (`database.py`), domain exceptions (`exceptions.py`, including `OpenDartError` for OpenDART failures)
- `app/clients/` — wrappers for external APIs (`opendart_client.py`: `fetch_financial_statement` calls OpenDART's `fnlttSinglAcntAll` endpoint (consolidated statements, `fs_div="CFS"`, only for now; an OFS fallback with an `fs_div` column is deferred) and returns a `FinancialStatement` schema; it reads total assets from `BS` and revenue and net income from `IS` or `CIS` (companies that present a single statement of comprehensive income have no `IS`), never from `SCE`, whose several `ifrs-full_ProfitLoss` rows hold differing equity-column amounts; returns `None` when there is no data or a required account is missing or has an empty amount (`not value`, so a real `"0"` still loads), raises `OpenDartError` on HTTP or API errors, including timeouts and connection failures, which it wraps from `httpx2.HTTPError` with `from e`; `fetch_companies` downloads `corpCode.xml`, unzips `CORPCODE.xml` in memory (`zipfile` + `io.BytesIO`) and parses it with `xml.etree.ElementTree` into a `list[Company]` of every company, listed or not, with a blank `stock_code` as `None`; HTTP errors, a non-ZIP body (e.g. an error message returned with HTTP 200), a missing `CORPCODE.xml` and malformed XML all raise `OpenDartError`)
- `app/models/` — SQLAlchemy ORM models (`company.py`, `financial_statement.py`), all inheriting from the single `Base` in `base.py`
- `tests/` — pytest tests, one file per domain (e.g. `test_financial_statements.py`); tests send requests through the whole app with `TestClient`; `conftest.py` points the app at `finsight_test`, then drops, recreates and seeds the tables once per test session (seed only the rows tests need); `test_opendart_service.py` tests both ingestion functions by calling the service directly with the OpenDART client function (`fetch_financial_statement`, `fetch_companies`) replaced by a fake via `monkeypatch` (tests never call the real API); it checks the summary counts and the loaded rows through the API (the company test also checks that an unlisted company returns 404), and deletes the rows it wrote in a yield fixture, including rows that should never have been written, so a failing test does not leak rows into other tests. Fake rows use made-up codes that no seed row or other test uses (e.g. not `99999999`, which `test_get_company_not_found` expects to be missing)
- `scripts/` — command-line entry points, run from the project root with `python -m scripts.<name>` (`ingest_companies.py` and `ingest_financial_data.py`: each opens a session with `SessionLocal`, calls one `opendart_service` function and reports the summary. `ingest_companies` prints it. `ingest_financial_data` configures logging at the start of `main()`: it creates `logs/` (gitignored), logs at INFO to the console and to `logs/ingest_financial_data.log` (appended across runs), sets the `httpx2` logger to WARNING so request URLs, which contain `crtfc_key`, never reach the log, and logs the final summary as `Finished: ...`. Run `ingest_companies` first, since `ingest_financial_data` loops over the companies already in the database)
- `alembic/` — migrations; `env.py` takes the URL from `Config` and compares against `Base.metadata`, so every model must be imported there or autogenerate misses it (or drops its table)

## Architecture rules
- OpenDART data is loaded ahead of time by an ingestion script, not fetched on demand: API routes only read from PostgreSQL and never call OpenDART
- Layering: Router → Service → Repository → Database
- Routers handle HTTP only: read path/query parameters and request bodies, call the layer below, and convert the result into an HTTP response (status code + `response_model`). No business logic in routers.
- Services contain business logic: rules and decisions about the domain (e.g. deciding which OpenDART data to ingest and how to save it). Services know nothing about HTTP.
- Repositories handle data access only: the only layer that knows where and how data is stored (PostgreSQL). No business rules, no HTTP.
- Introduce a service layer when a route needs logic beyond a single repository call (combining sources, applying rules, coordinating multiple repositories). Do not create pass-through services.
- Current state: `financial_statements.py` calls `financial_statement_service.py`, which coordinates two repositories (checks the company exists, then fetches its statements or one statement by year). `opendart_service.py` (`ingest_financial_statements(session, years) -> IngestionSummary`) loops over every company in the database and every year, fetches from the OpenDART client, upserts and commits once per company-year; `None` counts as skipped, `OpenDartError` rolls back and counts as failed (logged at WARNING), any other exception raised by the fetch (e.g. a `ValidationError` from malformed data) also rolls back and counts as failed, logged with its traceback via `logger.exception`, and the loop always continues (errors from the upsert or commit are not caught, so a database outage stops the run); it returns the counts and never prints. It logs through a module-level `logger = logging.getLogger(__name__)`: the running summary at INFO every 300 attempts (100 companies × 3 years), checked right after `attempted` is incremented and before the `try`, so failed attempts cannot skip it, and each failure at WARNING with the corp_code, year and error. Only the caller (the script) configures where logs go, so tests never write to the log file. `ingest_companies(session) -> CompanyIngestionSummary` fetches the full company list once, keeps companies whose `stock_code` is not `None` (listed only: a business rule, so it lives here, not in the client), upserts them and commits once (all-or-nothing); it does not catch `OpenDartError`, because with a single download there is nothing to continue with, and returns `total_fetched` and `list_loaded`. `companies.py` calls `company_repository.py` directly because each of its routes is a single repository call; a company service would only pass calls through.
- Sessions: one per request. Routers receive it with `session: Session = Depends(get_db)` and pass it, as the first argument, to services and repositories. Services and repositories take `session: Session` as their first parameter and never open or close a session; only `get_db` does.
- Not-found handling:
  - Repositories return `None` when an item does not exist; they never raise.
  - Services never use `None` to mean "not found": they raise a domain exception from `app/core/exceptions.py` (e.g. `CompanyNotFoundError`, `FinancialStatementNotFoundError`), one per distinct case. Return types therefore have no `| None` for not-found.
  - Routers catch each domain exception and raise `HTTPException(status_code=404)` with a matching `detail`. A router that calls a repository directly (e.g. `companies.py`) checks for `None` instead.
  - Only routers raise `HTTPException`.
- Empty collections are not "not found": a collection for an existing parent returns `[]` and the route responds 200 with `[]`.

## Conventions
- Type hints on every function signature, including return types
- Files end with a newline
- Route function naming: `get_<item>` for one resource, `list_<items>` for collections
- Routers import service modules, not functions (`from app.services import financial_statement_service`), so route names like `get_financial_statement` cannot shadow the service function
- Layer function prefixes: repositories `find_...` (lookup, returns `None`/`[]`), services `get_...` (applies rules, raises)
- Naming across layers: `companies.py` → `company_service.py` → `company_repository.py`
- Commit messages follow Conventional Commits (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`), imperative mood
- Test naming: `test_<route function>` for the success case, `test_<route function>_<case>` for others (e.g. `test_get_financial_statement_company_not_found`); expected values are hardcoded, never computed by the code under test
