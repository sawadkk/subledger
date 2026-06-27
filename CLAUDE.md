# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# SubLedger - SaaS Subscription & Billing System

## Stack
- Python 3.14, FastAPI + SQLAlchemy + Pydantic + PostgreSQL
- Repository + Service Layer pattern
- Dependency injection via FastAPI Depends
- Black for code formatting

## Commands
- Run app: `uvicorn app.main:app --reload`
- Run all tests: `pytest tests/ -v`
- Run a single test: `pytest tests/path/to/test_file.py::test_name -v`
- Start DB: `docker-compose up -d db`

## Project Structure
```
app/
  main.py        # FastAPI app instance, router registration, lifespan
  config.py      # Settings via pydantic-settings
  db.py          # SQLAlchemy engine, session factory, Base
  models/        # SQLAlchemy ORM models (one file per entity)
  schemas/       # Pydantic request/response schemas (one file per entity)
  repositories/  # DB access layer (one per model, no business logic)
  services/      # Business logic (one per domain)
  routes/        # API route handlers (one per domain)
tests/           # pytest tests, mirrors app/ structure
```

## Layer Rules
- **Routes**: HTTP concerns only — parse request, call service, return response. No business logic.
- **Services**: All business rules. Receive repositories via constructor injection (`__init__`).
- **Repositories**: All SQLAlchemy queries. Accept a `Session` in the constructor. No business logic.
- **Schemas**: Pydantic validation for request bodies and response models. Keep separate from ORM models.

## Code Style
- Type hints throughout
- Minimal comments
- Proper HTTP status codes: 400 Bad Request, 404 Not Found, 409 Conflict
- Meaningful error messages in `HTTPException(detail=...)`
