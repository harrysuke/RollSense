# RollSense

Architecture package for an interactive submission-grappling encyclopedia: a typed positional transition graph, multilingual alias search, and a review-gated data enrichment pipeline.

**Status:** architecture baseline 1.0 (2026-12-04). No application code is implemented yet; this repository contains the design decisions, schema and configuration needed to start Phase 0.

## Read this first

| Document | What it answers |
| --- | --- |
| [docs/sad.md](docs/sad.md) | The whole architecture: stack decisions, quality attributes, runtime views, deployment, risks |
| [docs/roadmap.md](docs/roadmap.md) | What gets built in which phase and what is explicitly out of scope |
| [docs/adr/README.md](docs/adr/README.md) | Why each hard decision was made |
| [schema.sql](schema.sql) | Executable SQLite schema — the source of truth for the data model |
| [docs/data-model.md](docs/data-model.md) | Entity semantics, invariants, aliasing and example graph queries |
| [docs/search-design.md](docs/search-design.md) | Typesense collections, synonyms, outbox sync and rebuild procedure |
| [docs/api-design.md](docs/api-design.md) | Endpoint inventory, DTOs, auth and contract generation |
| [docs/data-pipeline.md](docs/data-pipeline.md) | Scrape → normalise → enrich → review publication flow |
| [docs/architecture/README.md](docs/architecture/README.md) | C4 context, container and component views |

## Proposed layout (to be created in Phase 0)

```
apps/
  web/        Nuxt 3 SSR: technique pages, search UI, Vue Flow explorer
  api/        FastAPI: read endpoints, auth, moderation, canonical writes
  pipeline/   Python worker: scrape, LLM normalisation, YouTube enrichment
packages/
  contracts/  Pydantic models + generated TypeScript types
  domain/     Alias resolution, graph queries, taxonomy rules
  db/         SQLModel tables, Alembic migrations, vocabularies, seeds
config/
  typesense/  Collection schemas and synonym sets (already present)
data/         gitignored SQLite file, raw snapshots, checkpoints
docs/         This architecture package
```

## Resolved stack decisions at a glance

- **Nuxt 3 (Vue 3 + TypeScript)** for SEO-friendly SSR pages; Vue Flow for the explorer.
- **FastAPI (Python)** for the API; **SQLModel + Alembic** for SQLite. Drizzle is TypeScript-only and was rejected ([ADR-0002](docs/adr/0002-fastapi-sqlmodel-not-drizzle.md)).
- **SQLite** as the source of record; application-level RBAC now, PostgreSQL/Supabase RLS as a Phase 4 migration ([ADR-0003](docs/adr/0003-sqlite-first-with-postgres-rls-path.md)).
- **Typesense** as a rebuildable derived index kept in sync through a transactional outbox ([ADR-0004](docs/adr/0004-typesense-as-derived-index.md)).
- **Positions as nodes, techniques as typed edges** ([ADR-0005](docs/adr/0005-bimodal-graph-model.md)).
- **All scraped/LLM data passes a human review gate** ([ADR-0006](docs/adr/0006-provenance-and-review-gate.md)).

## Compliance note

Scrapers must respect `robots.txt` and rate limits; summaries are rewritten in our own words; the IBJJF rulebook is used as a checklist only and is not redistributed; only YouTube IDs and timestamps are stored, never video bytes. See the checklist in [docs/data-pipeline.md](docs/data-pipeline.md#7-legal-and-ethical-checklist).
