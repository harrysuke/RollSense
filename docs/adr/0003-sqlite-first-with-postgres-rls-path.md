# ADR-0003: SQLite first, application RBAC, PostgreSQL RLS later

- **Status:** Accepted
- **Date:** 2026-12-04
- **Deciders:** Software Architect

## Context

SQLite is explicitly requested and is ideal for a zero-ops, read-heavy encyclopedia with rare moderated writes. However, the brief also asks for "authentication and Row-Level Security out of the box" for crowdsourcing. SQLite has no row-level security. PostgreSQL/Supabase does, but introduces ops overhead and a second migration system during MVP.

## Decision

- Use **SQLite in WAL mode** as the system of record for MVP and Phase 1.
- Implement authorisation as **FastAPI dependency-based RBAC** (`READER`, `CONTRIBUTOR`, `EDITOR`, `MODERATOR`, `ADMIN`) with default-deny on `/v1/*` and explicit public allowlisting.
- All community submissions are **staged in `contributions` and moderated**; they never write canonical tables directly. This gives a stronger practical guarantee than RLS for the MVP.
- Constrain the DDL to a portable subset so migration to **PostgreSQL (Supabase) and genuine RLS** is a trigger-based Phase 2 change, not a rewrite.
- At Phase 1, add read replicas via litestream/libSQL if SSR read pressure demands it; the writer remains singular.

## Consequences

### Positive

- Zero-ops local development and single-file backup/restore.
- Moderation queue is a better fit for untrusted encyclopedia data than raw RLS alone.
- Schema portability preserves future options.

### Negative / risks

- RLS is not database-enforced in MVP; a bug in a FastAPI dependency could expose a write. Mitigation: default-deny router, integration tests per role, audit log.
- SQLite has one writer; bulk publications are batched and owned by one worker.
- The Phase 2 migration still needs a one-off ETL and validation pass.

## Alternatives considered

| Option | Why not |
| --- | --- |
| PostgreSQL/Supabase from day one | Ops overhead and cost disproportionate for a 150–200 technique MVP |
| SQLite + Supabase Auth only | Splits identity from data without gaining RLS; adds complexity without solving the stated need |
| Firebase/Firestore | Relational graph queries and faceted taxonomy are a poor fit for a document store |
