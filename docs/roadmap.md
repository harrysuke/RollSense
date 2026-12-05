# RollSense — Delivery Roadmap

## Scope control

The MVP is locked to the **standard IBJJF blue-belt core syllabus (~150–200 techniques)**. Anything outside that list enters the pipeline as a `needs_review` suggestion and is not built into the graph until the core flow works end to end.

## Phase 0 — Foundations ( architecture + contracts )

| Deliverable | Exit criterion |
| --- | --- |
| Schema and migrations | `schema.sql` applies cleanly; vocabularies seeded; FK checks pass |
| Pydantic contracts + generated TS types | `openapi-typescript` output committed; both typechecks pass |
| Locked syllabus file | 150–200 names with canonical slugs, review owner assigned |
| Controlled vocabularies | Positions, styles, rule sets, mechanics, belts finalised |
| Docker Compose skeleton | nginx → Nuxt + FastAPI + Typesense healthy |

## Phase 1 — Readable encyclopedia

| Deliverable | Exit criterion |
| --- | --- |
| SSR technique and position pages | Metadata + JSON-LD; core pages pre-rendered; TTFB < 300 ms |
| FastAPI read endpoints | Positions, techniques, graph, paths, search with contract tests |
| Typesense collections + synonyms | Canary queries (`armbar`, `juji gatame`, `armabar`) return Armbar |
| Outbox sync worker | Published edit visible in search < 30 s |
| Vue Flow explorer (read-only) | 200-node graph renders < 1 s with URL-encoded filters |
| Video facades | Click-to-load `youtube-nocookie` embed with `start_seconds` |

## Phase 2 — Data pipeline and review

| Deliverable | Exit criterion |
| --- | --- |
| Fetch policy + parsers | robots.txt respected; rate limits verified; raw snapshots deduped |
| LLM normaliser + alias resolver | ≥ 95% alias precision on a 50-item sampled gold set |
| YouTube enrichment | ≥ 80% of core techniques have ≥ 1 verified video; quota budget tracked |
| Moderation queue UI | Reviewer can approve/reject/edit a claim in one screen |
| Provenance browser | Any canonical field traceable to source + reviewer |

## Phase 3 — Crowdsourcing

| Deliverable | Exit criterion |
| --- | --- |
| Auth (magic link / OAuth) | Contributor roles enforced by default-deny router |
| Suggest transition / submit video form | Idempotent submissions with evidence URL and status tracking |
| Moderation workflow at scale | Review queue < 50 pending; audit log complete |
| Rate limiting and abuse controls | 10 submissions/hour/user; banned users cannot submit |

## Phase 4 — Scale-out

| Trigger | Change |
| --- | --- |
| SSR TTFB > SLO or > ~50 RPS | CDN/SWR tuning, read-only SQLite replica, layout cache |
| More than one trusted editor or need for DB-enforced RLS | PostgreSQL/Supabase migration using portable DDL subset |
| > 10k contributions | Event bus for search sync, Typesense cluster, synonym quality scoring |

## Explicitly out of scope for MVP

- Video hosting or downloads
- Full IBJJF rulebook text distribution
- Auto-publishing LLM output
- GraphQL API
- Native mobile apps
- Multi-tenant academies (that is Gymlytics' domain, not RollSense's)
- Niche variations outside the locked syllabus until the core graph is validated
