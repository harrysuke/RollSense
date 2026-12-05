# RollSense — API Design

## 1. Conventions

- Base path `/v1`; JSON only; UTF-8.
- All list endpoints are cursor-paginated: `?cursor=<opaque>&limit=20` (max 100). Responses include `next_cursor` and `has_more`.
- Errors use a stable envelope: `{ "error": { "code": "ALIAS_AMBIGUOUS", "message": "...", "retryable": false, "details": {...} } }`.
- Enums are uppercase strings exactly as defined in [schema.sql](../schema.sql). TS types are generated from FastAPI's OpenAPI document in CI (`openapi-typescript`).
- Public endpoints are cacheable (`Cache-Control: public, s-maxage=60, stale-while-revalidate=300`); write endpoints are `no-store`.
- All mutations require `Idempotency-Key` for contributions and editorial writes.

## 2. Endpoint inventory

### 2.1 System

| Method | Path | Auth | Purpose |
| --- | --- | --- | --- |
| GET | `/health` | Public | Liveness |
| GET | `/ready` | Internal | DB + Typesense reachability |
| GET | `/metrics` | Internal | Prometheus-formatted operational metrics |

### 2.2 Positions

| Method | Path | Auth | Notes |
| --- | --- | --- | --- |
| GET | `/v1/positions` | Public | Filters: `category`, `context`, `q` |
| GET | `/v1/positions/{slug}` | Public | Includes aliases and incoming/outgoing transition counts |
| GET | `/v1/positions/{slug}/transitions` | Public | `direction=in\|out`, `types=SWEEP,PASS` |

```json
{
  "id": "pos-half-guard",
  "slug": "half-guard",
  "name": "Half Guard",
  "aliases": ["Half-guard", "Meia guarda"],
  "category": "HALF_GUARD",
  "context": "BOTH",
  "transition_counts": { "in": 84, "out": 61 }
}
```

### 2.3 Techniques

| Method | Path | Auth | Notes |
| --- | --- | --- | --- |
| GET | `/v1/techniques` | Public | Filters: `style`, `mechanic`, `belt`, `gi_or_nogi`, `status` (public sees `CANONICAL` only) |
| GET | `/v1/techniques/{slug}` | Public | Detail: summary, steps, aliases, taxonomy, transitions, videos |
| GET | `/v1/techniques/{slug}/chains` | Public | Traverses `technique_links`; `relation` and `depth` params |
| POST | `/v1/techniques` | Editor+ | Creates a draft; promotes only via moderation |
| PATCH | `/v1/techniques/{id}` | Editor+ | Partial update; always writes audit + outbox |

```json
{
  "id": "tech-armbar",
  "slug": "armbar",
  "name": "Armbar",
  "aliases": [
    { "text": "Juji-gatame", "language": "ja", "style": "JUDO" },
    { "text": "Cross-body armbar", "language": "en", "style": "ANY" }
  ],
  "difficulty": "BEGINNER",
  "mechanics": ["JOINT_LOCK", "SUBMISSION"],
  "styles": ["BJJ", "JUDO"],
  "rule_sets": [{ "code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE" }],
  "steps": [{ "ordinal": 1, "text_md": "Isolate the arm ..." }],
  "transitions": [
    { "from": "closed-guard", "to": "armbar-finish", "type": "SUBMISSION" }
  ],
  "videos": [
    { "provider": "YOUTUBE", "external_id": "dQw4w9WgXcQ",
      "start_seconds": 42, "title": "...", "channel_name": "..." }
  ],
  "updated_at": "2026-12-04T09:30:00Z"
}
```

The API returns **video IDs only**. Rendering the facade/iframe is the web app's job (ADR-0008).

### 2.4 Graph and paths

| Method | Path | Auth | Purpose |
| --- | --- | --- | --- |
| GET | `/v1/graph` | Public | Subgraph for exploration |
| GET | `/v1/paths` | Public | Bounded path finding between positions |

`GET /v1/graph` parameters:

| Param | Default | Description |
| --- | --- | --- |
| `from` | — | Position slug or id; seed node |
| `to` | optional | Position slug or id; target node |
| `depth` | 2 | Hops from seed; hard cap 5 |
| `types` | all | Comma-separated transition types |
| `styles` | all | Comma-separated style codes |
| `mechanics` | all | Comma-separated mechanic codes |

Response:

```json
{
  "nodes": [
    { "id": "pos-half-guard", "name": "Half Guard", "category": "HALF_GUARD" }
  ],
  "edges": [
    { "id": "tr-sweep-scissor", "source": "pos-half-guard", "target": "pos-mount",
      "type": "SWEEP", "technique_id": "tech-scissor-sweep",
      "label": "Scissor Sweep" }
  ],
  "truncated": false,
  "applied_filters": { "depth": 2, "types": ["SWEEP"] }
}
```

`GET /v1/paths?from=bottom-side-control&to=back-control&max_hops=3` returns an ordered list of `{ technique, from, to, type }` steps using the recursive CTE in [data-model.md](data-model.md#9-example-queries). `max_hops` hard cap is 5; exceeding it is a 422, not a silent truncation.

### 2.5 Search

| Method | Path | Auth | Purpose |
| --- | --- | --- | --- |
| GET | `/v1/search` | Public | Full search with facets; proxy to Typesense alias `techniques` |
| GET | `/v1/search/suggest` | Public | Lightweight typeahead (name + aliases only) |

Parameters: `q`, `styles`, `rule_sets`, `gi_or_nogi`, `mechanics`, `from`, `belt`, `page`, `per_page`, `sort`. Response shape and mapping are specified in [search-design.md](search-design.md#4-query-mapping).

### 2.6 Contributions and moderation

| Method | Path | Auth | Purpose |
| --- | --- | --- | --- |
| POST | `/v1/contributions` | Contributor+ | Submit transition, alias, video or correction |
| GET | `/v1/contributions/mine` | Contributor+ | Own submission status history |
| GET | `/v1/moderation/queue` | Moderator+ | Claims + contributions needing review |
| POST | `/v1/moderation/{id}/approve` | Moderator+ | Promote claim/contribution to canonical tables |
| POST | `/v1/moderation/{id}/reject` | Moderator+ | Reject with reason; keeps evidence for audit |

Example contribution payload:

```json
{
  "kind": "NEW_TRANSITION",
  "payload": {
    "technique_slug": "scissor-sweep",
    "from_position_slug": "half-guard",
    "to_position_slug": "mount",
    "type": "SWEEP",
    "evidence_url": "https://www.youtube.com/watch?v=...",
    "note": "Common competition sequence"
  }
}
```

The API resolves slugs, validates enums, checks the transition uniqueness constraint, and returns `409 CONFLICT` with the existing edge when duplicated.

### 2.7 Internal endpoints

| Method | Path | Auth | Purpose |
| --- | --- | --- | --- |
| POST | `/v1/internal/search-sync/ack` | Service token | Acknowledge outbox batches |
| POST | `/v1/internal/cache-invalidate` | Service token | Invalidate Nuxt SWR keys for changed slugs |
| POST | `/v1/internal/claims` | Service token | Worker submits `source_claims` (never canonical rows) |

## 3. Authentication and authorisation

```
Reader ──magic link / OAuth──> Contributor ──promoted by admin──> Editor ──> Moderator ──> Admin
```

- JWT access token (15 min) + rotating opaque refresh token stored hashed.
- Role checks are FastAPI dependencies: `require_role(Role.MODERATOR)`.
- Default-deny on `/v1/*` except the explicit public allowlist (system, positions, techniques, graph, paths, search).
- Contributions are rate-limited (10/hour/user); moderation actions are audited.
- Service tokens are separate from user JWTs and restricted to `/v1/internal/*`.

## 4. Contract generation

1. Pydantic models in `packages/contracts` are imported by FastAPI route handlers.
2. `/openapi.json` is generated automatically.
3. CI runs `openapi-typescript http://localhost:8000/openapi.json -o packages/contracts/src/api.d.ts`.
4. Nuxt imports types from `@rollsense/contracts`; a typecheck failure blocks merge.

This keeps a Python backend and TypeScript frontend honest without a runtime shared library.

## 5. Versioning and compatibility

- Additive fields are non-breaking. Removing/renaming a field requires `/v2` with a 6-month overlap.
- Enum values are append-only; clients must treat unknown values as `OTHER`.
- The graph node/edge payload is versioned implicitly by `applied_filters` and is safe for Vue Flow to render without schema negotiation.
- Cached public GETs include an `ETag` derived from entity `updated_at` for conditional requests.
