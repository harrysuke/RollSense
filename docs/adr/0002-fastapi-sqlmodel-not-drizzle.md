# ADR-0002: FastAPI + SQLModel instead of Drizzle ORM

- **Status:** Accepted
- **Date:** 2026-12-04
- **Deciders:** Software Architect

## Context

The brief asks for a Python FastAPI backend *and* SQLite with Drizzle ORM. Drizzle is a TypeScript ORM; it cannot run inside a Python process. Keeping both would mean two schemas, two migration systems and two sources of truth for the same SQLite file — the exact inconsistency this architecture must avoid. The brief also asks for Python scrapers, Pydantic-based LLM normalisation and a Python data pipeline, which makes Python the natural home for shared domain types.

## Decision

- Use **FastAPI + Pydantic v2** for the API and **SQLModel / SQLAlchemy Core** for SQLite access and Alembic migrations.
- **Do not use Drizzle** in RollSense.
- Publish the API contract as OpenAPI and generate TypeScript types for Nuxt with `openapi-typescript` in CI.
- Keep the DDL portable (text UUIDv7 ids, ISO timestamps, text JSON, no SQLite-only features) so a future TypeScript service could adopt Drizzle without rewriting the schema.

## Consequences

### Positive

- One schema, one migration tool, one writer.
- Pydantic models are shared by the API, pipeline and LLM structured outputs.
- Type drift between Python and TypeScript is caught by a CI typecheck.

### Negative / risks

- Developers must run code generation after contract changes; stale generated types are possible locally (CI blocks merge).
- SQLModel is thinner than Drizzle's query builder; complex graph queries are plain SQL, which is acceptable and inspectable.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Drizzle + Nuxt server routes instead of FastAPI | Contradicts the explicit FastAPI/Python pipeline requirement and loses Pydantic sharing |
| Both Drizzle and SQLModel on the same DB | Two migration authorities; guaranteed drift |
| Raw sqlite3 everywhere | No typed models, no shared contract, slower development |
