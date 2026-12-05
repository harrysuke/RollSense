# C4 Level 2 — Containers

```mermaid
C4Container
    title Container diagram for RollSense
    updateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")

    Person(reader, "Grappler / student", "Reads pages, explores flows")
    Person(editor, "Curator / contributor", "Reviews data, submits suggestions")

    Container_Boundary(platform, "RollSense platform") {
        Container(nginx, "Reverse proxy", "nginx", "Only public port; routes / and /v1/*, TLS termination")
        Container(web, "Web app", "Nuxt 3, Vue 3, TypeScript, Tailwind, shadcn-vue", "SSR technique pages, search UI, Vue Flow graph explorer")
        Container(api, "API server", "Python, FastAPI, Pydantic v2", "Read endpoints, auth, moderation, canonical writes, search proxy")
        Container(worker, "Ingestion worker", "Python, Playwright/BeautifulSoup, Instructor", "Scrape → normalise → enrich → propose; checkpointed and idempotent")
        Container(sync, "Search sync worker", "Python", "Drains search_outbox into Typesense; rebuilds on version bump")
        Container(db, "Primary database", "SQLite (WAL) + SQLModel/Alembic", "Canonical positions, techniques, transitions, aliases, claims, contributions")
        Container(search, "Search index", "Typesense", "Typo-tolerant alias search, faceted filtering, synonym expansion")
    }

    Container_Boundary(contracts, "Shared workspace packages") {
        Container(pkg_contracts, "@rollsense/contracts", "Pydantic source + generated TS", "DTOs and enums shared by API and web")
        Container(pkg_domain, "domain", "Python", "Alias resolution, graph queries, taxonomy validation")
        Container(pkg_db, "db", "SQLModel + Alembic", "Tables, migrations, controlled vocabularies, seeds")
    }

    System_Ext(youtube, "YouTube Data API v3")
    System_Ext(llm, "LLM API")
    System_Ext(sources, "Public glossaries, GitHub datasets, rulebook checklist")

    Rel(reader, nginx, "HTTPS")
    Rel(editor, nginx, "HTTPS")
    Rel(nginx, web, "Proxy /")
    Rel(nginx, api, "Proxy /v1/*")

    Rel(web, api, "SSR + client JSON")
    Rel(api, db, "SQLModel queries and transactions")
    Rel(api, search, "Search proxy (scoped key)")
    Rel(sync, db, "Reads outbox, writes ack")
    Rel(sync, search, "Upserts derived documents")
    Rel(worker, sources, "Robots-checked, rate-limited GET")
    Rel(worker, llm, "Strict-schema extraction")
    Rel(worker, youtube, "Quota-aware lookup")
    Rel(worker, db, "Inserts raw_items + source_claims only")

    Rel(api, pkg_contracts, "imports")
    Rel(web, pkg_contracts, "generated types")
    Rel(api, pkg_domain, "imports")
    Rel(api, pkg_db, "imports")
    Rel(worker, pkg_domain, "imports")
    Rel(worker, pkg_db, "imports")
```

## Container responsibilities

| Container | Owns | Never does |
| --- | --- | --- |
| nginx | TLS, public entry point, proxy headers | Business logic, DB access |
| Web (Nuxt) | SSR pages, facet UI, Vue Flow rendering, URL state | Write to SQLite, hold privileged API keys |
| API (FastAPI) | Authorisation, moderation, canonical writes, OpenAPI contract | Scrape the web, embed YouTube players in responses |
| Ingestion worker | Source acquisition, parsing, LLM proposals, video lookup | Publish canonical rows without a reviewed claim |
| Search sync | Outbox drain, collection rebuild, alias swap | Mutate domain entities |
| SQLite | Durable system of record | Serve typo-tolerant search at scale (that is Typesense's job) |
| Typesense | Derived search projection | Act as a source of truth |
| `contracts` | DTO/enum definitions | Import platform-specific code |

## Deployment shape

- **MVP:** four containers (`nginx`, `web`, `api`, `typesense`) plus a one-shot `worker` profile. SQLite and Typesense use named volumes.
- **Phase 1:** `worker` and `sync` become separately scheduled containers; add a read-only SQLite replica for SSR traffic.
- **Phase 2:** replace SQLite with PostgreSQL using the portable DDL subset; container topology is unchanged.
