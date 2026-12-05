# RollSense — Architecture Decision Records

| ADR | Status | Decision |
| --- | --- | --- |
| [0001](0001-system-context-and-boundaries.md) | Accepted | System boundaries and the single-writer rule |
| [0002](0002-fastapi-sqlmodel-not-drizzle.md) | Accepted | FastAPI + SQLModel instead of Drizzle ORM |
| [0003](0003-sqlite-first-with-postgres-rls-path.md) | Accepted | SQLite now, application RBAC, PostgreSQL RLS later |
| [0004](0004-typesense-as-derived-index.md) | Accepted | Typesense as a rebuildable projection with outbox sync |
| [0005](0005-bimodal-graph-model.md) | Accepted | Positions as nodes, techniques as typed edges |
| [0006](0006-provenance-and-review-gate.md) | Accepted | Untrusted scrape/LLM data requires a review gate |
| [0007](0007-nuxt-ssr-and-shared-links.md) | Accepted | Nuxt SSR with URL-encoded graph state |
| [0008](0008-lazy-video-facades.md) | Accepted | Store video IDs only; lazy privacy-enhanced embeds |

Use [0000-template.md](0000-template.md) for new records. ADRs are immutable once accepted; supersede rather than edit. Keep the [SAD](../sad.md) in sync when a decision changes a boundary or technology.
