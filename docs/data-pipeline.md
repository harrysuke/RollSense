# RollSense — Data Collection & Enrichment Pipeline

## 1. Goal and non-goals

**Goal:** turn messy public sources into a reviewed, normalised core syllabus of 150–200 techniques with typed transitions, multilingual aliases, steps and video references.

**Non-goals:** scraping entire internet wikis, downloading videos, redistributing copyrighted prose, auto-publishing LLM output, or resolving every niche variation before the MVP.

## 2. Source strategy

| Source | Acquisition | What we extract | Constraint |
| --- | --- | --- | --- |
| BJJ Heroes technique archive | BeautifulSoup on static pages | Technique names, short descriptions, category hints | Rewrite in our own words; store source URL only |
| Wikipedia BJJ technique list | MediaWiki API (preferred) or HTML | Canonical English names, Japanese names | Respect licence/attribution |
| GitHub JSON/CSV datasets | GitHub API code search (`bjj-techniques`, `jiu-jitsu-api`) | Candidate names, aliases, existing edges | Verify licence; treat as untrusted proposals |
| IBJJF rulebook PDF | Manual/assisted checklist extraction | Technique names, legality, belt levels | Reference only; never redistribute PDF or bulk text |
| Community flowcharts (Reddit, Coggle, Miro) | Human-curated text outlines | Transition edges, common chains | Attribute community source; no diagram copying |
| YouTube Data API v3 | `search.list` + `videos.list` | Video IDs, titles, channels, duration | Quota-aware; no media bytes |

Every source gets a `sources` row with `kind`, `url`, `publisher`, `retrieved_at`, `license`, `robots_ok`. If `robots.txt` disallows a path, the fetch is skipped and recorded — no override.

## 3. Pipeline stages

```mermaid
flowchart TD
    A[Source registry] --> B{Fetch policy<br/>robots + rate limit + cache}
    B -->|allowed| C[Parser: BeautifulSoup / Playwright]
    B -->|blocked| Z[Skip + reason]
    C --> D[raw_items<br/>content_hash dedupe]
    D --> E[Vocabulary guard]
    E -->|unknown value| Q[Review queue: vocabulary suggestion]
    E -->|valid| F[LLM normalizer<br/>Instructor + Pydantic]
    F --> G[Alias resolver]
    G -->|ambiguous| Q
    G -->|resolved/new| H[Video enricher<br/>quota-aware]
    H --> I[Claim proposer<br/>source_claims: needs_review]
    Q --> J[Human moderator]
    I --> J
    J -->|approve| K[Canonical tables + search_outbox<br/>single transaction]
    J -->|reject| L[Keep evidence, record reason]
```

### 3.1 Fetch policy

- One user agent with contact info; 1 request / 2 seconds per host; exponential backoff on 429/5xx.
- Responses are cached by URL + `If-Modified-Since`; identical content produces the same `content_hash` and is skipped.
- Playwright is used only when a page is demonstrably JS-rendered; static HTML uses BeautifulSoup. Browser runs are capped and headless.
- Raw snapshots are stored under `data/raw/` (gitignored) with a retention policy, not in the repo.

### 3.2 Vocabulary guard

Before the LLM sees anything, candidate strings are matched against controlled vocabularies from `config/vocabularies/` and the DB tables. Unknown values are **not** invented as new enums; they become review-queue suggestions. This prevents the classic failure where "bottom side control", "side control bottom" and "Bottom Side Control" become three categories.

### 3.3 LLM normalisation

Structured output via Instructor + Pydantic, temperature 0, strict schema, prompt version recorded:

```python
class AliasDraft(BaseModel):
    text: str
    language: Literal["en", "pt", "ja", "ru", "es", "fr"]
    style: Literal["ANY", "BJJ", "JUDO", "SAMBO", "CATCH", "LUTA_LIVRE"]

class TechniqueDraft(BaseModel):
    canonical_name: str
    slug_hint: str
    aliases: list[AliasDraft]
    summary: str                      # our own words, <= 240 chars
    steps: list[str]                  # 3-8 short steps
    from_position: str                # MUST be a vocabulary slug
    to_position: str                  # MUST be a vocabulary slug
    transition_type: Literal["SWEEP", "PASS", "SUBMISSION", "ESCAPE",
                             "TAKEDOWN", "THROW", "RECOVERY", "TRANSITION", "PIN"]
    mechanics: list[str]              # MUST be vocabulary codes
    styles: list[str]
    confidence: float = Field(ge=0, le=1)
    needs_review: bool = True
```

The prompt includes the controlled vocabularies inline and explicitly asks for rewritten summaries (copyright) and `needs_review=True` when source text is ambiguous. The call is cached by `(content_hash, prompt_version)`.

### 3.4 Alias resolution

1. Exact `alias_norm` lookup in `v_alias_lookup` (indexed).
2. Fuzzy candidates with `rapidfuzz` token-set ratio ≥ 0.85.
3. If one candidate wins by ≥ 0.1 margin → attach draft to that entity with `confidence`.
4. Otherwise → create a `source_claims` row of type `ALIAS` with `status = NEEDS_REVIEW`.
5. **Never** auto-merge across different `style_id` values. "Keylock" in catch wrestling is not silently merged into BJJ Americana.

### 3.5 Video enrichment

- Query template: `"{canonical_name}" {style} tutorial bjj|judo|sambo`, one primary template per technique.
- `search.list` (100 quota units) → top 5; `videos.list` (1 unit) → metadata; keep top 1–3.
- Store only `external_id`, `title`, `channel_name`, `start_seconds`, `duration_seconds`, `language`, `thumbnail_url`.
- Cache by `(canonical_name, style, query_template_version)`; never re-query a technique on every run.
- Default daily budget: 8,000 of 10,000 units; overflow is queued for the next day. Request a quota increase before Phase 2.
- `start_seconds` defaults to 0; a reviewer can set a better timestamp from the contribution form.

### 3.6 Review gate and publication

All scraper/LLM output lands in `raw_items` + `source_claims`. A moderator sees a queue sorted by confidence and source trust:

- **Auto-approve allowlist:** verified YouTube ID with `confidence ≥ 0.99` and no conflicting claim.
- **Everything else:** human approves, rejects or edits. Approval promotes to canonical tables and writes `search_outbox` in the same transaction.
- Rejected claims remain as evidence; `claim_hash` prevents re-proposal loops.

### 3.7 Idempotency and restartability

| Mechanism | Guarantee |
| --- | --- |
| `raw_items.content_hash UNIQUE` | Re-fetching identical content is a no-op |
| `pipeline_runs.cursor` | Restart resumes at last completed item |
| LLM cache key `(content_hash, prompt_version)` | Prompt tuning does not refetch sources |
| YouTube cache key `(name, style, template_version)` | Quota is not wasted on retries |
| `source_claims.claim_hash UNIQUE` | Replay cannot create duplicate claims |
| Promotion guarded by claim status | Replay cannot re-promote a rejected claim |

## 4. Quality metrics

| Metric | Target | Why |
| --- | --- | --- |
| Core syllabus coverage | 100% of the 150–200 locked list | Scope gate for MVP |
| Alias precision (sampled) | ≥ 95% | Trust in cross-style search |
| Transition endpoints valid | 100% | Graph must not have dangling edges |
| Claims awaiting review | < 50 at any time | Review queue is not a bottleneck |
| YouTube coverage | ≥ 80% of canonical techniques | Every edge has a visual reference |
| Search zero-result rate | < 15% of queries | Detects vocabulary gaps |

## 5. Failure handling

| Failure | Behaviour |
| --- | --- |
| robots.txt disallow / 403 | Skip source, record reason, continue run |
| Parser produces no candidates | Mark `raw_items.status = REJECTED`, keep snapshot |
| LLM schema violation | Retry once with stricter prompt; then low-confidence claim |
| YouTube 403 quota exceeded | Defer to next day's run; no canonical data blocked |
| Ambiguous alias | Review queue; never auto-merge |
| DB write conflict | Retry with backoff; pipeline is the only bulk writer |

## 6. Operational commands (planned)

```bash
# Discover sources and refresh raw snapshots only
python -m rollsense_pipeline fetch --source wiki --limit 50 --dry-run

# Parse + normalise + enrich into claims (no canonical writes)
python -m rollsense_pipeline propose --source wiki --checkpoint

# Inspect what would be promoted
python -m rollsense_pipeline report --status needs_review

# Full rebuild of the derived search index
python -m rollsense_pipeline reindex --confirm
```

## 7. Legal and ethical checklist

- [ ] `robots.txt` checked and rate limits applied for every web source
- [ ] No verbatim long-form descriptions; summaries rewritten by LLM and reviewed
- [ ] Source URL and retrieval date stored with every claim
- [ ] IBJJF rulebook used as checklist only, not redistributed
- [ ] YouTube API ToS respected; no video downloads or offline caching of media
- [ ] Community flowchart outlines attributed; no image copying
- [ ] Contributor terms cover submitted content and moderation
