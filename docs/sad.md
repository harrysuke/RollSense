# RollSense — Software Architecture Document (SAD)

| Field | Value |
| --- | --- |
| Document version | 1.0 |
| Status | Baseline architecture for MVP / 0.1.0 |
| Last updated | 2026-12-04 |
| Owner | Software Architect (this engagement) |
| Scope | `C:\Users\jpbuser\Documents\BJJ\RollSense` |
| Related documents | [README](../README.md) · [C4 views](architecture/README.md) · [ADRs](adr/README.md) · [Data model](data-model.md) · [Search design](search-design.md) · [API design](api-design.md) · [Data pipeline](data-pipeline.md) · [Roadmap](roadmap.md) |

---

## 1. Architecture overview

RollSense is a **read-optimised, write-gated knowledge graph** for submission grappling. The canonical data lives in SQLite as a set of positions (nodes), techniques (edges), aliases, taxonomy facets, provenance claims and moderation records. Typesense is a **derived, rebuildable** search index. Nuxt 3 delivers SEO-friendly server-rendered technique pages and hydrates a Vue Flow graph explorer on the client. FastAPI is the only writer to SQLite; a Python ingestion worker enriches data through a review gate before it reaches canonical tables.

The architecture is shaped by four domain realities:

1. **A technique is relational, not a document.** One Armbar is a BJJ submission, a Judo *Juji-gatame*, a Sambo armlock, and a terminal node in several chains. Names, styles, rules and transitions are many-to-many.
2. **Data is gathered, not born.** Scraped and LLM-derived facts are untrusted until reviewed. Provenance is a first-class entity, not a log afterthought.
3. **Reads vastly outnumber writes.** Public pages and graph exploration are heavy; editorial writes are rare and moderated. This favours SSR caching, a dedicated search index, and a single-writer database.
4. **Scope must be bounded.** The MVP targets the ~150–200 move IBJJF blue-belt core syllabus. Every design decision is checked against "does this help ship and validate that core set?"

### 1.1 Design principles

| # | Principle | Consequence |
| --- | --- | --- |
| P1 | **One canonical writer** | FastAPI owns all SQLite writes; the pipeline writes through the same domain services, never around them. |
| P2 | **Search is a projection** | Typesense can be deleted and rebuilt from SQLite + `search_outbox`. It is never a source of truth. |
| P3 | **Untrusted until promoted** | Scraper/LLM output lands in `raw_items` and `source_claims`; only reviewed claims become canonical fields. |
| P4 | **Identity by alias, not by string** | Every lookup passes through normalised alias tables; "Juji-gatame" and "Armbar" resolve to one technique. |
| P5 | **URL is graph state** | `?from=half-guard&to=mount&types=sweep` fully describes a graph view, so any flow is shareable and indexable. |
| P6 | **Lazy media** | Only YouTube IDs and start seconds are stored; iframes are created on click via a privacy-enhanced facade. |
| P7 | **Bounded vocabulary** | Scrapers and LLM prompts are constrained by DB-backed controlled vocabularies; free-text taxonomy is rejected. |
| P8 | **Boring scale path** | Single node → read replicas → PostgreSQL + RLS. No microservices before the write boundary is proven. |

## 2. Technology stack and conflict resolution

The brief contains three internal contradictions. They are resolved explicitly below; each has an ADR.

| Layer | Decision | Rationale / resolution |
| --- | --- | --- |
| Frontend | **Nuxt 3 (Vue 3 + TypeScript), SSR + SWR** | Satisfies "Vue 3 (TypeScript)" and the Nuxt 3 recommendation. SSR gives technique pages SEO metadata and fast first paint. |
| Styling | **Tailwind CSS + shadcn-vue** | As requested; light theme by default. |
| Graph UI | **Vue Flow (`@xyflow/vue`) + dagre/ELK layout** | Positions as nodes, techniques as edges; layout computed in a web worker for large flows. |
| API | **FastAPI (Python 3.12), Pydantic v2** | Explicitly requested. FastAPI generates OpenAPI; TS client types are generated from it in CI. |
| ORM | **SQLModel / SQLAlchemy Core in Python** | **Drizzle is TypeScript-only and cannot run inside FastAPI.** Drizzle is not used. See ADR-0002. |
| Primary DB | **SQLite (WAL mode)** | As requested. Single writer, zero ops, portable snapshot for tests. |
| Search | **Typesense** | As requested: typo tolerance, synonyms, faceting, much lower RAM than Elasticsearch. |
| Ingestion | **Python + BeautifulSoup / Playwright, YouTube Data API v3, Instructor + Pydantic** | As requested; shares Pydantic contracts with the API. |
| Auth / RLS | **FastAPI application-level RBAC + moderation queue now; PostgreSQL/Supabase RLS later** | SQLite has no row-level security. See ADR-0003. |
| Deployment | **Docker Compose + nginx + GitHub Actions/GHCR** | Mirrors the convention used by the sibling `Gymlytics` project in this workspace. |

**Type contract flow:** Pydantic models → FastAPI OpenAPI → `openapi-typescript` → `packages/contracts/src/api.d.ts` → Nuxt. Both sides therefore agree on enum names and DTO shapes without a shared runtime language.

## 3. Quality attributes and SLOs

| Attribute | Target | Mechanism |
| --- | --- | --- |
| Search responsiveness | p95 < 150 ms for typeahead at 5k techniques | Typesense local collection; server-side scoped key; debounce 120 ms |
| Page performance | SSR TTFB < 300 ms; LCP < 2.5 s | Pre-rendered core syllabus pages, SWR caching, facade embeds |
| Graph interaction | First render < 1 s for 200 nodes / 400 edges | Worker-side layout, edge bundling, viewport culling |
| Data freshness | Published edit visible in search < 30 s | Transactional `search_outbox` + sync worker |
| Pipeline throughput | 200 core techniques enriched in ≤ 2 API days | Content-hash caching, checkpointed runs, quota-aware YouTube scheduler |
| Correctness | No orphan transitions; no cross-style alias auto-merge | FKs, composite unique indexes, human review gate |
| Recoverability | Full search rebuild < 10 min; DB restore < 15 min | Versioned Typesense collections + alias swap; nightly SQLite backup |
| Compliance | No redistribution of copyrighted text or video | Store facts + IDs, rewrite descriptions, retain source attribution only |

## 4. Proposed workspace map

```
RollSense/
├── apps/
│   ├── web/            Nuxt 3 SSR: technique pages, search UI, Vue Flow explorer
│   ├── api/            FastAPI: read/write endpoints, auth, moderation, search proxy
│   └── pipeline/       Python worker: scrape → parse → normalize → enrich → review queue
├── packages/
│   ├── contracts/      Pydantic models (source) + generated TS types from OpenAPI
│   ├── domain/         Shared Python rules: alias resolution, graph queries, taxonomy
│   └── db/             SQLModel tables, Alembic migrations, seed data, vocabularies
├── config/
│   ├── typesense/      Collection schemas and synonym sets
│   └── vocabularies/   Controlled position/technique/mechanic enums (seed source)
├── data/               (gitignored) SQLite DB, raw snapshots, checkpoints
├── docs/               This architecture package
├── docker-compose.yml  nuxt + api + worker + typesense + nginx
└── .env.example
```

Dependency direction: `apps → packages`; `web → contracts`; `api → contracts, domain, db`; `pipeline → contracts, domain, db`. Packages never import apps. `contracts` contains no platform APIs.

## 5. Architecture views

Authoritative C4 views are maintained separately:

| View | Document |
| --- | --- |
| L1 context — actors and external systems | [c4-context.md](architecture/c4-context.md) |
| L2 containers — apps, services, databases | [c4-container.md](architecture/c4-container.md) |
| L3 components — ingestion and enrichment internals | [c4-component-pipeline.md](architecture/c4-component-pipeline.md) |
| L3 components — graph explorer internals | [c4-component-explorer.md](architecture/c4-component-explorer.md) |

## 6. Runtime views

### 6.1 Public read path

```
Browser ──HTTPS──> nginx ──/──> Nuxt 3 SSR ──internal HTTP──> FastAPI /v1/*
                         └──/v1/*──> FastAPI ──SQLModel──> SQLite (WAL)
                                     └──httpx──> Typesense (search only)
```

Nuxt fetches on the server using an internal base URL; the browser never sees the API origin. `/v1/*` is proxied same-origin for client-side navigation and the search-as-you-type call. Public technique and position routes use `swr: true`; a published edit triggers a targeted cache invalidation through the search-outbox acknowledgement.

### 6.2 Search and faceting path

```mermaid
sequenceDiagram
    participant U as User
    participant W as Nuxt search UI
    participant A as FastAPI /v1/search
    participant T as Typesense
    participant D as SQLite

    U->>W: Types "juji gatame"
    W->>A: GET /v1/search?q=juji+gatame&facets=styles,gi_or_nogi
    A->>T: multi_search (query=synonym-expanded, facet_by=...)
    T-->>A: hits + facet_counts
    A->>D: hydrate canonical names + slug for top N hits
    D-->>A: canonical rows
    A-->>W: {results, facets, took_ms}
    W-->>U: Armbar (Juji-gatame) + facet chips
```

Facet filters are applied in Typesense; canonical hydration is applied in SQLite so the UI always shows the reviewed name, not a raw alias.

### 6.3 Graph exploration path

```
/explore?from=half-guard&to=mount&types=sweep
  → Nuxt parses URL → GET /v1/graph?from=...&to=...&depth=2
  → FastAPI recursive CTE over transitions → {nodes[], edges[]}
  → web worker computes dagre/ELK layout → Vue Flow renders
  → edge click → side drawer → GET /v1/techniques/:slug → lazy YouTube facade
```

For depth > 3 the API returns a subgraph plus `truncated: true`; the UI prompts the user to narrow facets instead of rendering an unbounded graph. The URL is the single source of graph state, so browser back/forward and shared links behave identically.

### 6.4 Ingestion and publication path

```mermaid
sequenceDiagram
    participant S as Web source
    participant P as Pipeline worker
    participant L as LLM (Instructor)
    participant Y as YouTube API v3
    participant D as SQLite
    participant T as Typesense sync

    P->>S: GET (robots.txt checked, 1 req / 2 s, cached)
    S-->>P: HTML / JSON
    P->>P: Parse → raw_items (content_hash dedupe)
    P->>L: Structured extraction with controlled vocabulary
    L-->>P: TechniqueDraft (Pydantic, temperature 0)
    P->>Y: search.list (quota-aware, cached) → video IDs
    Y-->>P: top 1–3 videos + titles
    P->>D: INSERT source_claims (status=needs_review) + raw_items
    Note over D: Human moderator approves claim
    D->>D: Promote to canonical tables + INSERT search_outbox (one transaction)
    D->>T: sync worker upserts derived document
    T-->>D: ack → mark outbox processed → invalidate SSR cache
```

Every arrow into canonical tables passes the review gate. The only exception is `video_references` with a machine-verified YouTube ID, which may be auto-promoted but remains flagged `source=YOUTUBE` and reversible.

## 7. Domain model summary

Full DDL is in [schema.sql](../schema.sql); the narrative is in [data-model.md](data-model.md).

| Concept | Table(s) | Role |
| --- | --- | --- |
| Position/state | `positions`, `position_aliases` | Vue Flow nodes; category (standing, guard, side control, mount, back, submission…). |
| Technique | `techniques`, `technique_aliases`, `steps` | Canonical move entity with multilingual names and ordered breakdown. |
| Transition | `transitions` | The typed edge: `technique_id` + `from_position_id` + `to_position_id` + `type`. |
| Chains | `technique_links` | Technique-to-technique relations: leads-to, follow-up, countered-by, variation-of. |
| Taxonomy | `styles`, `rule_sets`, `mechanics`, `belts` + join tables | Many-to-many facets: BJJ/Judo/Sambo, gi/no-gi, IBJJF/ADCC, joint lock/choke/throw… |
| Media | `video_references` | YouTube ID, start seconds, channel, language — never video bytes. |
| Provenance | `sources`, `source_claims` | Where a fact came from, who extracted it, confidence, review state. |
| Search sync | `search_outbox` | Transactional change feed consumed by the Typesense sync worker. |
| Crowdsourcing | `users`, `contributions`, `audit_log` | Suggestions, moderation decisions, append-only audit. |

**Key modelling decision:** the graph is *bimodal*. Nodes are positions; edges are techniques. A move that users think of as a node (e.g. "Armbar") is represented as a transition ending in the `armbar` submission-state position, so the same database supports both "flowchart browsing" and "technique detail pages" without duplicating content.

## 8. API surface

See [api-design.md](api-design.md) for request/response schemas.

| Group | Endpoints | Access |
| --- | --- | --- |
| System | `GET /health`, `/ready`, `/metrics` | Public / internal |
| Positions | `GET /v1/positions`, `/v1/positions/:slug`, `/v1/positions/:slug/transitions` | Public |
| Techniques | `GET /v1/techniques`, `/v1/techniques/:slug`, `/v1/techniques/:slug/chains` | Public |
| Graph | `GET /v1/graph`, `GET /v1/paths?from=&to=&max_hops=3` | Public |
| Search | `GET /v1/search`, `GET /v1/search/suggest` | Public |
| Contributions | `POST /v1/contributions`, `GET /v1/contributions/mine` | Authenticated |
| Moderation | `GET /v1/moderation/queue`, `POST /v1/moderation/:id/{approve,reject}` | Moderator+ |
| Editorial | `POST/PATCH /v1/techniques`, `/v1/positions`, `/v1/aliases` | Editor+ |
| Internal | `POST /v1/internal/search-sync/ack`, `POST /v1/internal/cache-invalidate` | Service token |

## 9. Database and search

- **SQLite** is the system of record: WAL mode, `foreign_keys=ON`, `busy_timeout=5000`, short transactions, one API process. ISO-8601 text timestamps, text UUIDv7 ids, JSON stored as text. Alembic migrations are forward-only.
- **Typesense** holds two collections: `techniques_v1` and `positions_v1`, exposed through versioned aliases. Synonym sets cover Juji-gatame↔Armbar, Americana↔Keylock↔V1 Armlock, and Portuguese/Japanese/Russian variants. Rebuilds write to a new suffixed collection and atomically swap the alias.
- **Sync** is an outbox poller with at-least-once delivery, monotonic `version` per entity, and idempotent upserts keyed by entity id. Search lag is exported as a metric.

## 10. Deployment view

| Concern | Implementation |
| --- | --- |
| Services | `nginx` (only public port), `web` (Nuxt SSR), `api` (uvicorn), `worker` (pipeline, optional profile), `typesense`. |
| Persistence | Named volume `rollsense-data` at `/data` for SQLite; `rollsense-typesense` for the index. |
| Entrypoint | API applies Alembic migrations on start; seed controlled vocabularies and the core syllabus only when the DB is new. |
| Search bootstrap | `worker` (or a one-shot init container) creates collections/synonyms if absent; API serves degraded keyword search from SQLite FTS5 if Typesense is down. |
| CI | `pnpm`/`uv` install → migrate a fresh test DB → typecheck → pytest + Vitest → build → Docker builds. |
| CD | GitHub Actions → GHCR images → `docker compose pull && up -d`; env-driven, optional SSH deploy as in the sibling project. |
| Scheduling | Ingestion runs as a tagged job (GitHub Actions cron or Compose profile), never inside the API process. |

## 11. Cross-cutting mechanisms

| Mechanism | Implementation |
| --- | --- |
| Authentication | Email magic link or OAuth for contributors; JWT access + hashed refresh tokens; service tokens for worker→API. |
| Authorisation | Default-deny on `/v1/*` except explicit public reads; role checks (`reader`, `contributor`, `editor`, `moderator`, `admin`) in FastAPI dependencies. |
| Idempotency | `raw_items.content_hash`, `pipeline_runs`, `search_outbox.version`, `contributions.idempotency_key`. |
| Alias resolution | NFKC + lowercase + accent-folded `alias_norm` column with a unique index; fuzzy fallback with a similarity threshold that never auto-merges across styles. |
| Validation | Pydantic at every boundary; LLM output uses strict Instructor schemas; enums validated against DB vocabularies. |
| Audit | Append-only `audit_log` for canonical mutations; `source_claims` keeps rejected evidence for learning. |
| Error policy | Typed errors with `code`, `message`, `retryable`; no raw scraped text in API responses. |
| Secrets | Env-driven; no API keys in the repo; `.env.example` documents every variable. |

## 12. Scale-out roadmap

| Phase | Trigger | Change |
| --- | --- | --- |
| 0 — MVP | Now | Single node, 150–200 techniques, SQLite + Typesense single instance, manual review. |
| 1 — Read scale | Traffic > ~50 RPS or SSR TTFB > SLO | Nuxt SWR/CDN, read-only SQLite replica via litestream/libSQL, layout cache, worker split into its own container. |
| 2 — Multi-editor | More than one trusted editor or need for DB-enforced RLS | Migrate to PostgreSQL (Supabase) using the portable DDL subset; keep Typesense projection unchanged. |
| 3 — Community graph | >10k contributions | Event bus for search sync, Typesense cluster, automated alias-quality scoring, regional synonym sets. |

The DDL deliberately avoids SQLite-only features (STRICT tables, generated columns, triggers) so Phase 2 is a mapping exercise, not a rewrite.

## 13. Risks and mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| YouTube quota: `search.list` costs 100 units, default 10,000/day (~100 queries) | Enrichment stalls | Cache by technique+query, prioritise core syllabus, batch across days, request quota increase before Phase 2. |
| Copyright / platform ToS | Legal exposure | Store IDs and rewritten summaries only; check `robots.txt`; attribute sources; no video downloads or full-text copies. |
| Alias collisions (e.g. "Armlock" across styles) | Wrong merges | Style-scoped aliases, confidence scores, human gate, never auto-merge across styles. |
| Scope creep | MVP never ships | Lock the blue-belt syllabus; everything else is a `needs_review` suggestion. |
| SQLite single writer | Write contention during bulk publication | Batch publications in short transactions; worker is the only bulk writer; Phase 1/2 path ready. |
| Search drift | Stale or missing results | Outbox + lag metric + nightly full rebuild with alias swap. |
| Graph explosion | UI freeze | Depth limit, `truncated` flag, worker layout, viewport culling. |

## 14. Decision index

| ADR | Decision |
| --- | --- |
| [0001](adr/0001-system-context-and-boundaries.md) | System boundaries and the single-writer rule |
| [0002](adr/0002-fastapi-sqlmodel-not-drizzle.md) | FastAPI + SQLModel instead of Drizzle |
| [0003](adr/0003-sqlite-first-with-postgres-rls-path.md) | SQLite now, application RBAC, PostgreSQL RLS later |
| [0004](adr/0004-typesense-as-derived-index.md) | Typesense as a rebuildable projection with outbox sync |
| [0005](adr/0005-bimodal-graph-model.md) | Positions as nodes, techniques as typed edges |
| [0006](adr/0006-provenance-and-review-gate.md) | Untrusted scrape/LLM data requires a review gate |
| [0007](adr/0007-nuxt-ssr-and-shared-links.md) | Nuxt SSR with URL-encoded graph state |
| [0008](adr/0008-lazy-video-facades.md) | Store video IDs only; lazy privacy-enhanced embeds |
