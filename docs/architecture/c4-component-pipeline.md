# C4 Level 3 — Components: ingestion and enrichment pipeline

```mermaid
C4Component
    title Component diagram for the RollSense ingestion worker

    Container(api, "FastAPI", "Python", "Canonical writer and review gate")
    ContainerDb(db, "SQLite", "System of record")
    System_Ext(web, "Public glossaries / GitHub datasets")
    System_Ext(llm, "LLM API")
    System_Ext(youtube, "YouTube Data API v3")

    Container_Boundary(worker, "Ingestion worker") {
        Component(scheduler, "Run Scheduler", "APScheduler / cron", "Quota-aware, checkpointed source runs")
        Component(robots, "Fetch Policy", "Python", "robots.txt check, 1 req / 2 s, UA, response cache")
        Component(parser, "Source Parsers", "BeautifulSoup + Playwright", "Static HTML first; browser only for JS-heavy pages")
        Component(vocab, "Vocabulary Guard", "domain package", "Rejects taxonomy values outside controlled enums")
        Component(normalizer, "LLM Normalizer", "Instructor + Pydantic", "Strict ExtractionResult; temperature 0; cached by content hash")
        Component(resolver, "Alias Resolver", "domain package", "Normalised alias lookup + fuzzy candidates; no cross-style auto-merge")
        Component(video, "Video Enricher", "httpx + YouTube API", "search.list budget, top 1–3 IDs, start_seconds")
        Component(proposer, "Claim Proposer", "domain package", "Writes source_claims with provenance and confidence")
        Component(checkpoint, "Checkpoint Store", "SQLite pipeline_runs", "Idempotent restart, per-source cursor")
    }

    Rel(scheduler, robots, "requests")
    Rel(robots, web, "GET")
    Rel(robots, parser, "cached raw HTML")
    Rel(parser, vocab, "candidate names")
    Rel(vocab, normalizer, "controlled vocabulary in prompt")
    Rel(normalizer, llm, "structured output request")
    Rel(normalizer, resolver, "TechniqueDraft")
    Rel(resolver, db, "alias index lookup")
    Rel(video, youtube, "quota-aware lookup")
    Rel(resolver, video, "canonical technique ids")
    Rel(video, proposer, "video candidates")
    Rel(proposer, db, "INSERT raw_items + source_claims")
    Rel(proposer, api, "notify review queue")
    Rel(checkpoint, db, "run state")
    Rel(scheduler, checkpoint, "resume / skip completed")
```

## Stage contract

| Stage | Input | Output | Failure behaviour |
| --- | --- | --- | --- |
| Fetch policy | Source URL | Cached response + `source` row | Skip disallowed URL; record reason; continue run |
| Parser | Raw HTML/JSON | `RawItem` with `content_hash` | Quarantine parse errors; never guess |
| Vocabulary guard | Candidate strings | Allowed enum codes or reject | Reject unknown values; add to review queue as vocabulary suggestion |
| LLM normalizer | `RawItem` + vocabularies | `TechniqueDraft` (Pydantic) | Retry once with stricter prompt; then `needs_review` with low confidence |
| Alias resolver | Draft names + aliases | Existing entity id or `new_candidate` | Ambiguous matches are queued, never merged |
| Video enricher | Canonical name + style | ≤3 `video_references` candidates | Quota exhausted → defer to next day's run |
| Claim proposer | All of the above | `source_claims` rows | One transaction per item; rollback on error |

## Idempotency rules

1. `raw_items.content_hash` is unique per source; re-fetching identical content is a no-op.
2. `pipeline_runs` stores a per-source cursor and stats JSON; restarts resume from the last completed item.
3. LLM calls are cached by `(content_hash, prompt_version)` so prompt tuning can be measured without refetching.
4. YouTube lookups are cached by `(canonical_name, style, query_template_version)`; quota is treated as a scarce production resource.
5. Claim promotion is guarded by `source_claims.status`; replaying a run cannot create duplicate canonical rows.

## Quota budget example

Default YouTube quota is 10,000 units/day; `search.list` costs 100 units. The 200-move core syllabus therefore needs ~200 units if each move is queried once, but 2–3 query templates per move can exhaust a day. Design consequence: one primary template per move, cached results, and a queue that spreads retry/enrichment work across days.
