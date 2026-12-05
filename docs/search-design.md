# RollSense — Search Design (Typesense)

## 1. Role of the search index

Typesense is a **derived projection** of SQLite. It provides what SQLite cannot economically do:

- typo-tolerant search-as-you-type (`armabar` → `Armbar`)
- multi-language synonym expansion (`Juji-gatame` → `Armbar`)
- faceted counts across style, gi/no-gi, position, mechanic and belt in one request

It is never the source of truth. It can be dropped and rebuilt from SQLite at any time. All results are hydrated back through SQLite so the UI shows reviewed canonical names.

## 2. Collections

| Collection | Alias | Document source |
| --- | --- | --- |
| `techniques_v1` | `techniques` | `techniques` + aliases + taxonomy joins + transition endpoints + video count |
| `positions_v1` | `positions` | `positions` + `position_aliases` |

Schemas live in [../config/typesense/collections.json](../config/typesense/collections.json); synonym sets in [../config/typesense/synonyms.json](../config/typesense/synonyms.json). Application code always queries the **alias**, never the suffixed collection, which makes rebuilds atomic.

### 2.1 Techniques document shape

```json
{
  "id": "tech-armbar",
  "name": "Armbar",
  "aliases": ["Juji-gatame", "Cross-body armbar", "V1 Armlock"],
  "summary": "Hyperextends the elbow from a dominant position.",
  "steps_text": "1. Isolate the arm ... 2. ...",
  "styles": ["BJJ", "JUDO"],
  "rule_sets": ["IBJJF_GI", "IBJJF_NOGI"],
  "gi_or_nogi": "BOTH",
  "mechanics": ["JOINT_LOCK", "SUBMISSION"],
  "min_belt": "WHITE",
  "from_positions": ["CLOSED_GUARD", "MOUNT"],
  "to_positions": ["ARM BAR"],
  "transition_types": ["SUBMISSION"],
  "video_count": 3,
  "updated_at": 1764840000
}
```

`updated_at` is the default sorting field. `slug` is stored with `index: false` so the API can build links without paying for another index.

### 2.2 Typo tolerance

| Setting | Value | Reason |
| --- | --- | --- |
| `num_typos` | 2 for words ≥ 7 chars, 1 for 4–6 chars | Avoids false positives on short technique names |
| `min_len_1typo` | 4 | "kimura" misspellings still match |
| `min_len_2typo` | 7 | "guillotine" misspellings still match |
| `prefix` | true, with `drop_tokens_threshold` tuned | Supports typeahead on partial names |
| `prioritize_exact_match` | true | Canonical names rank above alias matches |

### 2.3 Synonyms

Multi-way sets for true equivalence:

- `Armbar`, `Juji-gatame`, `Ude-hishigi-juji-gatame`, `Cross-body armbar`
- `Americana`, `Keylock`, `V1 Armlock`, `Ude-hishigi-waki-gatame`
- `Rear Naked Choke`, `RNC`, `Hadaka-jime`, `Mata-leão`
- `Guard`, `Full Guard`, `Closed Guard` (position collection)

One-way sets for colloquialisms that should map to a canonical term but not broaden the canonical query: `Heel hook` → `Leg lock`, `Buggy` → `Berimbolo`.

Synonyms are versioned with the collection. A synonym change triggers a full reindex so ranking is reproducible.

## 3. Sync architecture

```mermaid
flowchart LR
    A[FastAPI canonical write] --> B[(SQLite search_outbox)]
    B --> C{Outbox poller<br/>2 s, batch 100}
    C -->|UPSERT / DELETE| D[(Typesense alias: techniques)]
    C -->|ack| B
    C --> E[metrics: sync_lag_seconds]
    F[Nightly rebuild job] --> G[techniques_v2]
    G --> H{validate docs + synonyms}
    H -->|ok| I[alias swap techniques → v2]
    I --> J[delete techniques_v1]
```

### 3.1 Transactional publication

Promotion writes the canonical row and one `search_outbox` row **in the same SQLite transaction**. The poller:

1. Selects up to 100 rows where `processed_at IS NULL`, ordered by `created_at`.
2. Builds a document from the entity id (always current DB state, never stale payload).
3. Upserts to Typesense with doc id = entity id (idempotent).
4. Marks the outbox row processed and records `version`.
5. On failure, increments `attempts` with exponential backoff; after 10 attempts the row is dead-lettered and surfaced in `/metrics`.

Delete operations remove the document but keep a tombstone in the outbox until acknowledged, preventing resurrection by an older upsert.

### 3.2 Full rebuild

1. Create `techniques_v2` from the versioned schema file.
2. Stream all canonical techniques from SQLite in pages of 500.
3. Import documents and install synonym sets.
4. Validate document count and a set of canary queries (`armbar`, `juji gatame`, `armabar`).
5. Atomically move the alias `techniques` to `v2`; delete `v1`.

Rebuild is safe during normal writes: outbox rows produced mid-rebuild are replayed after the alias swap because their `version` is newer than the snapshot watermark.

### 3.3 Degraded mode

If Typesense is unavailable, `/v1/search` falls back to SQLite FTS5 (`technique_fts`) with a `degraded: true` response flag and no synonym expansion. The UI shows a "limited search" notice. This keeps the encyclopedia usable during index maintenance without pretending typo tolerance exists.

## 4. Query mapping

Client request:

```
GET /v1/search?q=juji+gatame&styles=BJJ,JUDO&gi_or_nogi=BOTH
    &mechanics=JOINT_LOCK&from=GUARD&page=1&per_page=20
```

FastAPI maps it to Typesense:

```
q=juji gatame
query_by=name,aliases,summary
query_by_weights=4,3,1
filter_by=styles:=[BJJ,JUDO] && gi_or_nogi:=BOTH
         && mechanics:=JOINT_LOCK && from_positions:=GUARD
facet_by=styles,gi_or_nogi,mechanics,from_positions,min_belt
num_typos=2
prefix=true
page=1&per_page=20
```

Facet values are collected in the same request, so chips update without a second round trip. The API then hydrates slug/canonical name from SQLite and returns:

```json
{
  "results": [{ "id": "tech-armbar", "name": "Armbar", "slug": "armbar",
                "matched_alias": "Juji-gatame", "styles": ["BJJ","JUDO"] }],
  "facets": { "styles": { "BJJ": 812, "JUDO": 143 } },
  "took_ms": 24,
  "degraded": false
}
```

## 5. Security and operations

- Browser never receives the admin Typesense key. FastAPI uses a scoped **search-only** key; the sync worker uses the write key from env.
- Rate limit `/v1/search` per IP; debounce 120 ms in the UI.
- Export metrics: `typesense_request_latency_ms`, `search_zero_result_rate`, `sync_lag_seconds`, `outbox_depth`.
- Alert when `sync_lag_seconds > 30` for 5 minutes or zero-result rate exceeds 15%.
- Nightly backup: export Typesense state via the rebuild job; SQLite backup is authoritative.
