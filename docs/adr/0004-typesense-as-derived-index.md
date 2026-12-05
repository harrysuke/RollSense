# ADR-0004: Typesense as a rebuildable derived index with outbox sync

- **Status:** Accepted
- **Date:** 2026-12-04
- **Deciders:** Software Architect

## Context

SQLite FTS5 handles basic matching but not typo tolerance, curated cross-language synonyms or simultaneous faceted counts. Requirements call for instant search-as-you-type and filtering by style + gi/no-gi + position at once. Elasticsearch would satisfy this but has a much larger RAM/ops footprint than this project needs.

## Decision

- Adopt **Typesense** with two collections: `techniques_v1` and `positions_v1`, accessed through versioned aliases.
- Treat the index as **derived**: SQLite is authoritative; Typesense can be dropped and rebuilt.
- Use a transactional **`search_outbox`** change feed: canonical promotion writes the outbox row in the same SQLite transaction, and a sync worker upserts idempotently by entity id.
- Support **atomic full rebuilds** by importing into a suffixed collection, validating canary queries, then swapping the alias.
- Provide a **degraded SQLite FTS5 fallback** when Typesense is unavailable, with an explicit `degraded` response flag.

## Consequences

### Positive

- Typo tolerance, synonyms and facets without Elasticsearch's operational cost.
- Search freshness target (< 30 s) is measurable via `sync_lag_seconds`.
- Reindexes never block reads because of the alias swap.

### Negative / risks

- Eventual consistency: a just-approved edit may take a few seconds to appear. Mitigated by the freshness SLO and lag alert.
- Two systems must be kept in sync; dead-letter handling is required.
- Synonym changes require full reindex for reproducibility.

## Alternatives considered

| Option | Why not |
| --- | --- |
| SQLite FTS5 only | No typo tolerance, no curated synonyms, weak facets |
| Meilisearch | Viable, but Typesense was explicitly named and has stronger facet/synonym ergonomics for this use case |
| Elasticsearch | Excessive RAM and ops overhead for ≤ 10k documents |
| Search inside Nuxt SSR only | Client-side typeahead would still need a dedicated index |
