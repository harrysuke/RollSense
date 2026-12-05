# ADR-0001: System boundaries and the single-writer rule

- **Status:** Accepted
- **Date:** 2026-12-04
- **Deciders:** Software Architect

## Context

RollSense has three very different workloads: public read traffic (SSR pages, search, graph exploration), editorial writes (moderation, contributions), and bulk untrusted ingestion (scrapers, LLM, YouTube). Letting all three write to the database makes provenance impossible to enforce and creates write contention on SQLite.

## Decision

1. **FastAPI is the only component that writes canonical tables.** The Nuxt app never touches SQLite; the ingestion worker only writes `raw_items`, `source_claims` and its own `pipeline_runs` state.
2. **The pipeline proposes, humans (or a narrow allowlist) dispose.** Promotion to canonical tables happens through a FastAPI-mediated transaction.
3. **Typesense is a derived projection** consumed through a versioned alias and kept current by an outbox poller.
4. **The web app encodes graph state in the URL** so any view is shareable and SSR-friendly.

These boundaries are shown in [../architecture/c4-container.md](../architecture/c4-container.md).

## Consequences

### Positive

- Every canonical row has a clear provenance chain and an audit entry.
- SQLite has one writer, so WAL mode is sufficient for the foreseeable MVP.
- Components can be deployed and scaled independently when needed.

### Negative / risks

- The pipeline cannot bulk-promote reviewed data without going through the API; this is intentional but adds an internal HTTP hop.
- Internal service endpoints need service-token security and monitoring.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Pipeline writes canonical tables directly | Bypasses validation, audit and outbox; provenance becomes best-effort |
| Browser writes SQLite via WASM | No server-side authority; moderation and SEO impossible |
| Microservice per workload | Unjustified at 150–200 techniques; raises ops cost before product fit is proven |
