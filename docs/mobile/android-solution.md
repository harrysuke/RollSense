# RollSense — Android Application Solution Design

| Field | Value |
| --- | --- |
| Document version | 1.1 |
| Status | Implemented — verified against the code in `apps/android/` |
| Last updated | 2026-12-10 |
| Owner | Mobile Application Developer (this engagement) |
| Scope | `apps/android/` — Android client for the existing RollSense API |
| Platform | Android 8.0+ (API 26), Kotlin, Jetpack Compose, Android Studio |
| Related | [SAD](../sad.md) · [API design](../api-design.md) · [Data model](../data-model.md) · [Search design](../search-design.md) · [Roadmap](../roadmap.md) · [Architecture review](architecture-review.md) · [Gamification design](gamification-design.md) |

**How to read this document.** v1.1 was corrected against the built client. Where the plan and the code disagreed, the code won and the text changed — the discrepancies are recorded in [`architecture-review.md`](architecture-review.md) as findings F1–F10, and each affected section here says so. Sections describing a *target* rather than the present state are labelled as such (§3.2 is the main one). The progress layer is specified separately in [`gamification-design.md`](gamification-design.md) and is referenced, not duplicated, here.

---

## 1. Purpose and positioning

### 1.1 Why a native client

`docs/roadmap.md` lists native mobile apps as out of MVP scope. That was the right call while the graph was unvalidated. The reason to revisit it now is not "we should have an app" — it is that three properties of the product are actively hostile to a browser:

1. **The dojo has no signal.** Basements, concrete walls, airplane mode on the way to training. A web app that needs the network to show a technique is useless exactly when the technique matters. Offline is the single strongest argument for native here, and it is a data-layer problem, not a UI problem.
2. **The graph is a two-handed, zoom-and-pan interaction.** On a 390 dp-wide viewport, a desktop force layout becomes a hairball. Mobile needs a different graph idiom, not a shrunken one.
3. **Search is used mid-rep, one-handed, with sweaty hands.** That is a different ergonomic contract from a desktop search page with a 24 px result row.

### 1.2 What this app is not

| Not this | Why |
| --- | --- |
| A WebView wrapper | Throws away offline, gesture, and performance gains; the only thing it preserves is the URL. |
| A second writer | SAD principle **P1** — FastAPI is the only canonical writer. Android writes *contributions*, never canonical rows. |
| The dashboard, ported | `/v1/dashboard` recomputes a large multi-competition payload per request. Mobile shows four headline figures, cached for a day. |
| A video host | ADR-0008 and the compliance note: only YouTube IDs and timestamps are stored, never bytes. |
| An iOS app | Out of scope now, but §3.2 keeps domain and data in pure-Kotlin modules so a KMP shared core is a later extraction, not a rewrite. |

### 1.3 Product principles, inherited and extended

The SAD's eight principles apply unchanged. Three mobile-specific ones are added:

| # | Principle | Consequence |
| --- | --- | --- |
| P9 | **Local database is the read model** | Every screen observes Room, never a network response directly. The network only fills the database. |
| P10 | **Deterministic layout over pretty layout** | The graph uses a computed ring layout, not a physics simulation. Same input → same pixels, so it is testable and never janks. |
| P11 | **One thumb, gloves optional** | Primary actions sit in the lower 40% of the screen; minimum 48 dp targets; destructive actions are never adjacent to navigation. |

---

## 2. Constraints inherited from the existing system

These are facts read from `apps/api`, not aspirations. The client design must fit them.

| Constraint | Detail | Consequence for Android |
| --- | --- | --- |
| Single-writer API | All canonical data is read-only over HTTP | Client is read-heavy; only `/v1/contributions` mutates, and it writes a queue row |
| Pagination is not uniform | Lists return `next_cursor` + `has_more`; search returns `page`/`per_page` + `has_more` | Two paging adapters, not one. Do not "unify" them into a single cursor abstraction |
| Error envelope | `{ "error": { "code", "message", "retryable", "details" } }` | One `ApiError` sealed type maps to user copy. `retryable` drives the retry affordance |
| 429 is unlabelled | `main.py` maps status→code but has no 429 entry, so rate limiting surfaces as `API_ERROR` with `retryable:false` | Detect rate limiting by HTTP status, not by code. See §10 |
| Enums are append-only | API design §5: clients must treat unknown values as `OTHER` | Every enum decodes through a tolerant parser with an `UNKNOWN` fallback. A new server enum must never crash an old build |
| Detail is rich, list is thin | `/v1/techniques` returns 8 fields; `/v1/techniques/{slug}` returns aliases, steps, transitions, videos, links, rule sets | List screen renders from cache; detail is a second fetch that must degrade gracefully offline |
| Video is IDs only | `external_id`, `start_seconds`, `thumbnail_url` | No ExoPlayer. Thumbnail + explicit hand-off to YouTube (see §8.4) |
| Graph is capped | `depth ≤ 5`, truncates at 200 nodes / 400 edges, returns `truncated` | Mobile requests `depth ≤ 2` by default and renders ≤ 36 nodes. `truncated` is surfaced, not hidden |
| Auth is a cookie today | `POST /v1/auth/demo-login` sets `rollsense_session` (HttpOnly, `secure=False`), `GET /v1/auth/me` reads it | Google Sign-In via Credential Manager + `/v1/auth/google` returns a Bearer token; cookie still supported for the web app |
| Public GETs are cacheable | `Cache-Control: public, s-maxage=60, stale-while-revalidate=300` | Client TTL aligns at 60 s; ETag revalidation is the real win once implemented |

### 2.1 Endpoints the client uses

| Endpoint | Used by | Cache policy | Offline behaviour |
| --- | --- | --- | --- |
| `GET /v1/stats` | Home | 6 h | Last cached values, marked stale |
| `GET /v1/search` | Search | none (live) | Falls back to local FTS |
| `GET /v1/search/suggest` | Search typeahead | 24 h | Local FTS prefix match |
| `GET /v1/techniques` | Catalogue, sync | 1 h + ETag | Room only |
| `GET /v1/techniques/{slug}` | Detail, sync | 7 d + ETag | Room only |
| `GET /v1/techniques/{slug}/chains` | Detail "follow-ups" | 7 d | Room only |
| `GET /v1/positions` | Explore picker | 7 d | Room only |
| `GET /v1/positions/{slug}` | Position detail | 7 d | Room only |
| `GET /v1/positions/{slug}/transitions` | Position detail | 7 d | Room only |
| `GET /v1/graph` | Explore | 10 min | Locally computed from Room edges |
| `GET /v1/paths` | Explore "routes" | 10 min | Locally computed BFS (same cap: 5 hops) |
| `GET /v1/belts` | Curriculum | 24 h | Room only |
| `GET /v1/belts/{code}/techniques` | Curriculum detail | 24 h | Room only |
| `POST /v1/contributions` | Contribute | never | Queued, retried by WorkManager |
| `POST /v1/auth/google` | Login with Google | none | Server-verified Google ID token |
| `POST /v1/auth/logout` | Sign-out | none | Clears local session; server deny-lists the token |
| `GET /v1/auth/me` | Profile header | 1 h | Signed-in user from Bearer token or cookie |
| `GET /v1/contributions/mine` | Profile | 1 min | Last cached list |

`/v1/dashboard`, `/v1/moderation/*`, `/v1/internal/*` are **not** consumed in v1. Moderation stays on the web: it is a desk activity with bulk actions and an audit trail, and shipping it to a phone invites mis-taps on canonical data.

---

## 3. Architecture

### 3.1 Layers

```
┌──────────────────────────────────────────────────────────────┐
│ UI          Compose screens · ViewModels (StateFlow<UiState>) │
├──────────────────────────────────────────────────────────────┤
│ Domain      use cases · graph layout · search normalisation   │
│             progress derivation · pure Kotlin, no Android      │
├──────────────────────────────────────────────────────────────┤
│ Data        repositories (single source of truth = Room)      │
│             RemoteDataSource (Retrofit) · LocalDataSource     │
│             SyncEngine (WorkManager) · Outbox                 │
├──────────────────────────────────────────────────────────────┤
│ Platform    Room · DataStore · OkHttp · Coil · WorkManager    │
└──────────────────────────────────────────────────────────────┘
```

Two rules make this more than a diagram:

- **The UI never sees a DTO.** Retrofit returns `TechniqueDto`; the mapper produces `Technique`; Room stores a third shape (`TechniqueEntity`). Three shapes sounds like ceremony, but it is what lets the server rename a field without a UI change, and lets the cache schema evolve without a migration of the wire model.
- **The repository is the only thing that knows both sides.** `TechniqueRepository.observe(slug): Flow<Technique?>` reads Room; `refresh(slug)` writes Room. Screens call the first and trigger the second.

**The domain layer holds exactly two pure functions, and both earn the label.** `RingLayout.layout(...)` turns a graph into coordinates without touching Android; `ProgressEngine.derive(...)` turns progress rows plus belt totals plus the catalogue into a `ProgressSnapshot`, with `today` passed in rather than read. Neither does I/O, neither holds state, and both are covered by unit tests that run on the JVM. The full progress specification is in `gamification-design.md`; the architectural point here is only that progress is a *derived read model*, not a stored score — see §5.1's note on `technique_progress`.

### 3.2 Module graph

**Target graph.** The split below is what the app should grow into; it is not what ships today.

```
:app
 ├── :feature:search      :feature:technique   :feature:explore
 ├── :feature:positions   :feature:belts       :feature:contribute
 ├── :feature:profile
 └── :core:designsystem   :core:ui             :core:data
                            ├── :core:network
                            ├── :core:database
                            └── :core:model   (pure Kotlin, KMP-ready)
```

**Actual graph today: one Gradle module.** Everything lives under `:app` and the boundaries are enforced by *package*, not by module:

```
:app  dev.rollsense.app
 ├── core/model        core/network      core/database
 ├── core/data         core/progress     core/designsystem
 ├── core/ui           core/util
 ├── feature/{home,techniques,technique,explore,belts,profile,position,login,search}
 └── navigation
```

The package layout mirrors the module graph one-for-one, so extracting a module later is a directory move plus a `build.gradle.kts`, not a refactor. The dependency rule is the same and is reviewed by eye: a feature may depend on `core/*`, never on another feature.

**Why one module now.** The build-parallelism argument only pays off once there is more than one developer compiling concurrently. With a single author, the 14-module configuration overhead is a straight loss, and Gradle's configuration time was already the dominant cost in a cold build. The trade is reversible and is the reason the packages were kept aligned with the intended modules.

| Module | Contains | Depends on |
| --- | --- | --- |
| `:core:model` | Domain types, enum parsers, graph value objects | nothing (JVM-only, no Android) |
| `:core:network` | Retrofit interfaces, DTOs, interceptors, `ApiError` | `:core:model` |
| `:core:database` | Room entities, DAOs, FTS, migrations | `:core:model` |
| `:core:data` | Repositories, sync engine, outbox | network, database, model |
| `:core:progress` | `ProgressEngine` — pure XP / level / streak derivation | model |
| `:core:designsystem` | Theme, colour, type, belt palette, icon set | — |
| `:core:ui` | Shared composables: chips, badges, empty/error states, skeletons | designsystem |
| `:feature:*` | Screen + ViewModel + route | data, ui |

**Why the split, and why it is not what shipped.** Feature modules give real build parallelism and enforce the dependency rule (a feature cannot reach into another feature) with the compiler rather than with review. For a team of one to three, roughly seven modules is the upper bound of what stays pleasant — beyond that, Gradle configuration time eats the benefit.

The team is one person, so the split was not taken: the app is a single `:app` module and the boundaries above are enforced by package structure. What that costs is compile-time enforcement — nothing stops a feature from importing another feature's ViewModel. What it keeps is the dependency *direction*, which is the part that matters when the modules are eventually extracted. Extraction is a directory move per module, because the package layout already matches the graph above.

### 3.3 UI state contract

Every screen exposes exactly one state type and one event channel:

```kotlin
sealed interface TechniqueUiState {
    data object Loading : TechniqueUiState
    data class Ready(
        val technique: Technique,
        val isStale: Boolean,          // served from cache, refresh in flight
        val chains: List<Chain>,
    ) : TechniqueUiState
    data class Failed(val error: ApiError, val cached: Technique?) : TechniqueUiState
}
```

Rules:
- `StateFlow<UiState>`, collected with `collectAsStateWithLifecycle()`.
- No `LiveData`, no `MutableState` in the ViewModel, no business logic in composables.
- `Failed` carries `cached` so an offline user sees the record with a stale banner instead of an error page. This is the difference between "usable in a basement" and "not".

### 3.4 Single activity, typed navigation

One `MainActivity`, `NavHost` with type-safe routes via kotlinx.serialization:

```kotlin
@Serializable data object SearchRoute
@Serializable data class TechniqueRoute(val slug: String)
@Serializable data class ExploreRoute(val from: String? = null, val to: String? = null,
                                     val depth: Int = 2, val types: List<String> = emptyList())
```

`ExploreRoute` deliberately mirrors the web's query contract (`?from=&to=&depth=&types=`) so SAD principle **P5** survives the port: a shared link and an in-app graph state are the same object.

---

## 4. Technology decisions

| Concern | Choice | Rejected alternative | Why |
| --- | --- | --- | --- |
| UI toolkit | Jetpack Compose (Material 3) | Views + XML | Graph canvas and dynamic edge colouring are far cheaper in Compose; no XML/Compose split |
| DI | Hilt | Koin, manual | Compile-time graph validation; WorkManager and ViewModel integration is first-party |
| HTTP | Retrofit + OkHttp | Ktor client | Team already reads OpenAPI-shaped REST; OkHttp interceptors give ETag, retry and logging for free |
| JSON | kotlinx.serialization | Moshi, Gson | `ignoreUnknownKeys` + custom enum serializers; no reflection, R8-friendly |
| Local DB | Room + FTS4 | SQLDelight, raw SQLite | FTS for offline search; annotation processing already in the build via Hilt |
| Preferences | DataStore (Proto) | SharedPreferences | Async, transactional, no ANR on main thread |
| Paging | Paging 3 | manual offset | List endpoints are cursor-based; `PagingSource` models that cleanly |
| Images | Coil 3 | Glide | Compose-native, `AsyncImage` with crossfade; smaller surface |
| Background work | WorkManager | foreground service | Sync is deferrable; retry with backoff is built in |
| Video | YouTube deep link + optional WebView facade | ExoPlayer/Media3 | YouTube ToS forbids stream extraction; mirrors ADR-0008's facade decision |
| Screenshot tests | Roborazzi (or Paparazzi) | emulator screenshots | JVM-only, deterministic, runs in CI without an AVD |
| Build | Gradle KTS + version catalog | Groovy + ext | One place to bump versions; no `buildSrc` ceremony |

**Versions are pinned in `gradle/libs.versions.toml` and nowhere else.** The scaffold in `apps/android/` carries a known-good set; treat it as a starting point to bump, not a claim about the newest release.

---

## 5. Data layer

### 5.1 Room schema

The schema below is the **actual** schema, generated from `RollSenseDatabase` v2 and verified against `app/schemas/dev.rollsense.app.core.database.RollSenseDatabase/2.json`. Thirteen tables.

```sql
techniques(id PK, slug, name, summary, descriptionMd, difficulty, riskLevel,
           beltCategory, stylesCsv, mechanicsCsv, updatedAt, detailFetchedAt)
technique_aliases(techniqueId, text, language, style, PK(techniqueId,text,language,style))
steps(techniqueId, ordinal, textMd, PK(techniqueId,ordinal))
transitions(id PK, techniqueId, fromSlug, toSlug, fromName, toName, type)
videos(techniqueId, externalId, title, channelName, startSeconds, durationSeconds,
       thumbnailUrl, isPrimary, PK(techniqueId,externalId))
technique_links(techniqueId, targetSlug, targetName, relation, weight,
                PK(techniqueId,targetSlug))
rule_sets(techniqueId, code, legality, minBelt, notes, PK(techniqueId,code))
positions(id PK, slug, name, category, context, description, incoming, outgoing)
belts(code PK, name, orderIndex, count)
technique_fts(FTS4: techniqueId, name, aliases, summary)   -- tokenizer: simple
sync_state(key PK, value)
technique_progress(slug PK, state, belt, markedAt, updatedAt)
progress_activity(day PK, marks)
```

Notes that matter:

- **Two planned tables were collapsed into columns.** `technique_styles` and `technique_mechanics` are `stylesCsv` / `mechanicsCsv` on `techniques`. Both are only ever read as a set to render chips, never joined on, so a join table would buy nothing and cost two queries per technique.
- **`position_aliases` and `contribution_outbox` do not exist yet.** Position aliases have no reader on mobile; the contribution flow is still the §9.1 placeholder, so there is no outbox to drain. Both are correctly absent rather than wrongly empty.
- `detailFetchedAt` is per-row and nullable. A technique opened yesterday is complete offline; one only seen in a list is a stub. The detail screen checks this column and decides whether to show the full record or a "needs connection" panel for the missing sections.
- `transitions` stores slugs, not ids, because every navigation target is a slug and the graph payload already carries both. Storing ids would force a join on every tap.
- `positions` uses `incoming`/`outgoing` (not `inCount`/`outCount`) — these are the API's own field names, kept verbatim so the DTO→entity mapping stays a straight copy.
- **FTS4 over FTS5 for API 26 compatibility.** The tokenizer is Room's default `simple`, and the *write* path folds text through the same `SearchText.fold()` the query path uses (NFD → strip diacritics → lowercase → punctuation to space). Folding on both sides is what makes `juji` match `Jūji-gatame`; the tokenizer alone will not do it, because `simple` splits on non-alphanumerics but does not remove combining marks. This is deliberately a *different* mechanism from the server's `alias_key` and only approximately equal — see §6.
- `technique_progress` is keyed by **slug**, not by row id, and carries no foreign key to `techniques`. A catalogue re-sync deletes rows absent from the server; a learner's history must survive that. `belt` is captured at mark time so a later server-side rule-set correction cannot silently move a technique — and its history — into a different belt.
- `markedAt` and the `progress_activity.day` key are **epoch day indices** (`LocalDate.toEpochDay()`), not timestamps. Streak arithmetic is then integer comparison, and no wall-clock value is ever read while rendering.
- `sync_state` is a plain key/value store, not the planned `(etag, lastSyncAt, snapshotVersion)` triple. The etag and snapshot columns have no writer yet; adding them before they are used would be speculative.

### 5.2 Sync algorithm

```
on app start / pull-to-refresh / periodic (WorkManager, 24 h, unmetered preferred):
  1. GET /v1/techniques?limit=100  (follow next_cursor to exhaustion)
     → upsert technique stubs; delete rows absent from the server set
  2. For each stub where detailFetchedAt IS NULL OR updatedAt > local.updatedAt:
       GET /v1/techniques/{slug}
       → upsert detail, aliases, steps, transitions, videos, links, rule sets
       (bounded concurrency 4; abort remaining on HTTP 429 and reschedule)
  3. GET /v1/positions?limit=100 (follow cursor) → upsert positions
  4. GET /v1/belts?preview=0 → upsert belt counts
  5. Rebuild FTS rows for changed techniques
  6. Record lastSyncAt
```

Two properties are deliberate:

- **Delete-on-absence is scoped to the full first page set.** If step 1 fails halfway, do not delete anything — a partial page would silently wipe half the catalogue.
- **Detail fetch is incremental, driven by `updated_at`.** The API has no `updated_since` filter today (§10), so the client compares against the local row. That is O(n) requests on a cold install and O(changed) afterwards. Acceptable at ~200 techniques; it becomes a real cost at 2 000, which is exactly why §10 proposes the delta endpoint before the catalogue grows.

### 5.3 Cold start and the bundled snapshot

First launch with no signal must still work. Ship a compressed snapshot in `assets/` (a pre-populated Room database, or a gzipped JSON set that the first open imports):

- Generated by a Gradle task that walks the public API and emits `catalogue-snapshot.db`, committed by CI on `main`.
- Size budget: **≤ 8 MB** for ~200 techniques with full detail. If it exceeds that, ship stubs only and fetch detail on demand.
- `snapshotVersion` is compared to `sync_state`; a newer bundled snapshot is imported on upgrade, then normal sync takes over.
- The import runs in a `RoomDatabase.Callback` on a background dispatcher, with the UI showing the home screen's skeleton rather than a blocking splash.

This is the feature that justifies the app. It should be built in the first phase, not the last.

### 5.4 Cache policy summary

| Data | TTL | Served offline | Eviction |
| --- | --- | --- | --- |
| Technique detail | 7 d | yes, with stale badge after 7 d | LRU by `detailFetchedAt` if DB > 25 MB |
| Lists / positions / belts | 24 h | yes | never (small) |
| Graph | 10 min | recomputed locally from `transitions` | n/a |
| Stats | 6 h | yes, marked stale | n/a |
| Search | live | local FTS | n/a |

---

## 6. On-device search

The server's search (`apps/api/search.py`) is alias-aware with curated synonyms, prefix/substring scoring and bounded Levenshtein tolerance. Reproducing that exactly on-device would mean porting `expand_query`, the synonym file and the scorer — and then keeping two implementations in sync forever.

**Decision: do not port the scorer. Port the index and the normalisation, and accept a simpler ranker.**

| Server behaviour | On-device approach |
| --- | --- |
| Alias table lookup | `technique_aliases` copied verbatim; FTS indexes `name + aliases + summary` |
| Diacritic folding, case folding | `Normalizer.NFD` + strip marks + lowercase, applied on write and query |
| Curated synonyms (`keylock` → `americana`) | Ship `synonyms.json` as an asset; expand the query into OR terms before hitting FTS |
| Prefix / substring / typo tolerance | FTS4 prefix (`token*`) + `LIKE '%q%'` fallback for ≥ 4 chars; no Levenshtein |
| Ranked with `matched_alias` | Rank by (exact name) > (name prefix) > (alias exact) > (alias prefix) > (summary); surface `matched_alias` when the hit came from an alias |

The contract is explicit: **offline search may return fewer results than online search, and never different canonical records.** When the network is available the app calls `/v1/search` and treats the local result as a fallback, not a merge. Merging two rankers produces an ordering nobody can explain.

Test the parity with a fixed query set (`armbar`, `juji gatame`, `armabar`, `keylock`, `scissor sweep`, `小手返し`, `meia guarda`) asserted against recorded server responses — the same canary list the roadmap already uses for Typesense.

---

## 7. Graph rendering on mobile

This is the one screen where a direct port fails. Vue Flow on a 390 dp viewport with 84 edges is unreadable, and a force simulation re-runs on every recomposition.

### 7.1 Layout: focus + concentric rings

```
        ○ chokes
   ○ ──────── ○ ──────── ○        ring 2 (2 hops)
        │   ╲   │
     ○ ─┼───── focus ─────┼─ ○    ring 1 (1 hop)
        │   ╱   │
        ○ ──────── ○
```

1. BFS from the focus position, level = hop count (1..depth).
2. Radius `r(h) = 104.dp + (h - 1) * 96.dp`, clamped so ring 2 stays inside a 360 dp canvas at 1× zoom.
3. Within a ring, order nodes by the **barycentre of their parents' angles** (the classic Sugiyama-style sweep), then distribute evenly with a minimum 28 dp arc gap. Ties break on slug, so ordering is stable.
4. One relaxation pass: nodes are pushed apart *tangentially only* (radius is fixed), so rings never collapse and the result stays deterministic.
5. Edges are quadratic Béziers bowed outward; parallel edges between the same pair get an increasing offset index so `SWEEP` and `SUBMISSION` between the same two positions are both visible.
6. If a ring would exceed 14 nodes, aggregate the tail into a `+N more` node that expands on tap.

Determinism is the point: same payload → identical pixels → screenshot-testable, no animation jank, no "why did the graph move" bug reports.

### 7.2 Interaction

| Gesture | Result |
| --- | --- |
| Tap node | Re-root: `ExploreRoute(from = slug)`, re-query graph |
| Tap edge | Bottom sheet: technique name, type badge, "Open technique" |
| Long-press node | "Route to here" → sets `to`, switches to Routes tab |
| Pinch / drag | Zoom 1×–3× / pan, via `graphicsLayer` on a single container (no recomposition) |
| Double tap | Zoom to fit |

### 7.3 Accessibility and the list escape hatch

A canvas is invisible to TalkBack. Therefore:

- Every node and edge carries `semantics { contentDescription = ... }`.
- A segmented control switches **Map / List**. The list groups transitions by hop, then by type, and is the canonical accessible representation. It is also genuinely better one-handed, so it is not a grudging fallback.
- Transition type is never encoded by colour alone: the map draws a distinct dash pattern per type, and the legend pairs swatch + label.

### 7.4 Routes tab

`/v1/paths` answers a better mobile question than "show me everything": *"I'm in bottom side control, how do I get to the back?"* The tab is a two-picker form plus an ordered step list, each step linking to its technique. Offline, run the same bounded BFS over Room (max 5 hops, 20 paths) — the dataset is small enough that this is milliseconds.

---

## 8. UX, navigation, and design system

### 8.1 Screen map

```
Home ─┬─ Search ──── Results ──── Technique detail ─┬─ Position detail
      ├─ Techniques ────────────────────────────────┤
      ├─ Explore ── (Map | Routes) ─────────────────┘
      ├─ Belts ──── Belt detail ──── Technique detail
      └─ Profile ─┬─ My contributions
                  ├─ Offline & storage
                  ├─ Appearance (system / light / dark)
                  └─ About & licences
```

Five destinations in the bottom bar: **Home, Techniques, Explore, Belts, Profile**. Search is not a tab — it is a field on Home that opens a full-screen results route, which is one tap fewer than a tab and does not spend a fifth of the bar on a text input. Positions live under Explore (they are the graph's vocabulary, not a separate destination) and are reachable from any technique's "Leads to" list.

**Progress appears on four surfaces and adds no fifth tab.** The bottom bar stays at five:

| Surface | Shows | Why there |
| --- | --- | --- |
| Technique detail | `MarkToggle` — New / Learning / Learned | The only place a mark can be made; it sits above the action bar, in the thumb zone |
| Home | Learned-of-syllabus bar + level chip | The headline number, where a returning user lands |
| Belts | Two-tone bar per belt (`learned` solid, `learning` tinted) | The screen that already organises by belt |
| Profile | XP, level, streak, best streak, per-belt breakdown, device-local disclosure | The audit view — the only place XP is shown as a number |

The level chip is deliberately *not* the headline anywhere. It sits beside the syllabus bar rather than replacing it, because the bar moves at a constant rate and the level does not.

### 8.2 Screen specifications

| Screen | Primary job | States that must be designed |
| --- | --- | --- |
| Home | Resume or start a search in one tap | first run (no snapshot yet), ready, stale stats, offline |
| Search | Alias-aware query, filters as a sheet | idle (recent + suggestions), typing (local suggest), results, empty, offline-local, error |
| Technique detail | Read the record, watch, navigate onward, mark progress | loading skeleton, full, stub-only (detail not fetched), stale, 404 (delisted), marked / unmarked |
| Position detail | Understand where a position sits and what leaves from it | loaded, no cached transitions (offline, partial) |
| Explore · Map | Understand the neighbourhood of a position | loading, rendered, truncated, too-many-nodes aggregated, offline-computed |
| Explore · Routes | Get from A to B | no route found, route found, `max_hops` exceeded |
| Positions | Browse the vocabulary | list, detail with in/out tabs |
| Belts | "What should I learn next" | list with counts, detail, empty belt, no progress yet |
| Contribute | Submit a transition / video / alias | form, validating, submitting, queued offline, submitted, rate-limited (429), duplicate (409) |
| Profile | Account, offline state, appearance, progress audit | signed out, signed in, sync in progress, sync failed, zero progress |

Two state rules worth stating because they are usually missed:

- **404 is not an error page.** A delisted technique (`status != CANONICAL`) returns 404. Show "this technique is no longer in the reviewed catalogue" with a search field, and delete the local row so it stops appearing offline.
- **429 is a first-class state.** Contribution limits are 10/hour. Show the reset time, keep the draft, and disable submit — do not let the user retype it.

A third rule, new with the progress layer: **every progress surface must have a designed zero state.** A learner who has marked nothing is the *common* case on first launch, not an edge case. Bars render at zero rather than being hidden, because a hidden bar reads as "this feature does not exist" while a zero bar reads as "you have not started yet".

### 8.3 Design system mapping

The web tokens in `apps/web/assets/css/main.css` translate directly:

| Token | Web | Compose |
| --- | --- | --- |
| `brand-600` | `#4F46E5` | `primary` |
| `brand-50/100` | tints | `primaryContainer` / surface tints |
| `emerald-500` | `#10B981` | `tertiary` (positive / legal) |
| `ink-50…900` | slate ramp | `surface`, `surfaceVariant`, `onSurface`, `outline` |
| `amber-500` | `#F59E0B` | warning (restricted legality, stale) |
| `rose-700` | `#BE123C` | `error` (illegal, destructive) |
| Manrope | display | `FontFamily` display, bundled variable font |
| Inter | body | `FontFamily` body, bundled variable font |

- **Dynamic colour is disabled.** Material You would repaint the brand indigo into the user's wallpaper palette, and the indigo/emerald pair carries meaning (brand vs legal). Offer light/dark/system only.
- **Dark theme is a remap, not an inversion**, mirroring `main.css`: `brand-600` becomes a light indigo (`#A5B4FC`) for text, while solid CTAs keep `#4F46E5` with white labels. This is the exact bug the web CSS comments call out; do not re-introduce it.
- **Belt palette** lives in `:core:designsystem` as `BeltColors`, sourced from the same hex values the web uses, with an `UNKNOWN` grey fallback.
- Type scale: display 32/28 (Manrope 800), title 22/18 (Manrope 700), body 15 (Inter 400), label 12 uppercase tracking 0.08em (Inter 600). Minimum 12 sp; respect `fontScale` to 200%.

### 8.4 Video

No embedded player by default. A technique shows up to four `VideoCard`s: thumbnail (Coil, 16:9), title, channel, duration, and a "Watch on YouTube" action.

- Tap → `Intent` to `vnd.youtube:{id}?t={start_seconds}` with an `https://www.youtube.com/watch?v=…&t=…` fallback via `Intent.createChooser`.
- Optional in-app: a `WebView` loading `https://www.youtube-nocookie.com/embed/{id}?start={s}` only after an explicit tap, matching ADR-0008's click-to-load facade. Default **off** in v1 — the intent hand-off is fewer moving parts, keeps the WebView out of the process, and respects the user's existing YouTube session.
- Never auto-play, never preload video bytes.

---

## 9. Auth and contribution flow

### 9.1 What is implemented now

Android uses **Credential Manager with Google Sign-In**:

- `LoginScreen` builds a `GetCredentialRequest` with `GetGoogleIdOption`,
  requesting the ID token for the web OAuth client ID configured in
  `local.properties` (`rollsense.google.webClientId`).
- The ID token is sent to the new `POST /v1/auth/google` endpoint.
- The API verifies the token with Google's public keys, ensures the audience
  matches `ROLLSENSE_GOOGLE_CLIENT_ID`, and returns a stateless signed session
  as `{ access_token, token_type: "Bearer", expires_in, user }`.
- The Android app stores the session in a DataStore-backed `SessionStore`; an
  OkHttp interceptor attaches `Authorization: Bearer <token>` automatically.
- `ProfileScreen` observes `AuthRepository.session` and switches between a
  **Guest** state with a **Sign in with Google** button and a signed-in state
  with the user's display name, email, and a sign-out action.
- Sign-out calls `POST /v1/auth/logout` before clearing local state. The API
  deny-lists the session's `jti`, so the bearer token stops working immediately
  even if copied.

Configuration required:

```properties
# apps/android/local.properties
rollsense.google.webClientId=<web-client-id>.apps.googleusercontent.com
```

```sh
# apps/api environment
ROLLSENSE_GOOGLE_CLIENT_ID=<same-web-client-id>.apps.googleusercontent.com
```

### 9.2 Why this is not the final production auth shape

Google Sign-In is a fast, secure starting point, but it has two limitations:

1. **Not every user has or wants a Google account.** A public release needs a
   second factor-agnostic path (magic links or passkeys) that does not depend on
   a single identity provider.
2. **Refresh tokens and short-lived access tokens are still missing.** The
   current bearer token is valid for 7 days with no rotation. A production
   deployment should follow the original `docs/api-design.md` §3 plan:
   JWT access tokens (~15 min) plus rotating opaque refresh tokens stored in
   `EncryptedSharedPreferences`.

### 9.3 Recommended production shape

Keep the Google path, but add a token service behind it:

| Endpoint | Request | Response |
| --- | --- | --- |
| `POST /v1/auth/google` | `{ "id_token": "..." }` | `{ access_token, token_type: "Bearer", expires_in, refresh_token, user }` |
| `POST /v1/auth/refresh` | `{ "refresh_token": "..." }` | rotated pair |
| `POST /v1/auth/revoke` | `{ "refresh_token": "..." }` | `{ "ok": true }` |

Client side:
- Short access token in memory only.
- Refresh token in `EncryptedSharedPreferences` (Keystore-backed).
- `Authenticator` on OkHttp refreshes on 401 once, then surfaces
  `UNAUTHENTICATED`.

### 9.4 Contribution submission

```
1. Build payload, generate idempotencyKey = UUID.randomUUID() ONCE per draft
2. Insert into contribution_outbox (status = PENDING)
3. Enqueue OneTimeWorkRequest with network constraint + exponential backoff
4. Worker POSTs with header Idempotency-Key
   201 → mark SENT, store server id
   409 → mark DUPLICATE, show "already recorded" with the existing edge
   429 → mark RATE_LIMITED, retry after Retry-After (or 1 h)
   4xx → mark FAILED with the server message; do not retry
   5xx / IO → retry with backoff, max 5 attempts
```

The idempotency key is generated at draft creation and persisted, not at send time. That is the whole point of the header: a retry after a timeout must not create a second contribution.

---

## 10. API changes required

The client can ship against today's API, but four gaps will hurt. Each is small and worth scheduling before public release.

| # | Gap | Impact if unaddressed | Proposed change | Size |
| --- | --- | --- | --- | --- |
| 1 | No short-lived access-token rotation | Stolen bearer token is valid for 7 days | Add `/v1/auth/refresh` and shorten access-token TTL to ~15 min | ~30 lines |
| 2 | Google-only identity provider | Users without Google accounts cannot sign in | Add magic-link or passkey path to `/v1/auth/token` | ~1 day |
| 3 | No delta or snapshot endpoint | Cold sync = 1 + N requests; snapshot must be generated by a crawler | `GET /v1/export/snapshot?since=` (versioned zip/SQLite) **or** `?updated_since=` on `/v1/techniques` | ~40 lines |
| 4 | ETag documented, not implemented | Every revalidation re-downloads the body | Emit `ETag: W/"<hash(max updated_at)>"`, honour `If-None-Match` → 304 | ~15 lines |
| 5 | 429 missing from the error-code map | Client cannot distinguish rate limiting from a generic failure | Add `429: "RATE_LIMITED"` to `codes` in `http_error_handler` | 1 line |

Two smaller observations, worth a ticket but not blocking:

- `GET /v1/techniques` has no `fields=` sparse fieldset; the list payload carries `summary` for every row even when the client renders only names. At ~200 rows this is noise, at 2 000 it is 200 KB.
- The current Google Sign-In flow stores the access token in DataStore (not encrypted). Replacing this with `EncryptedSharedPreferences` for the refresh token is required before the first Play upload.
- `GET /v1/dashboard` recomputes the entire multi-competition analysis per request with no cache key. Fine for a web page behind SWR; wrong for a mobile client polling it. The client avoids it in v1, but the endpoint should eventually accept `?scope=headline`.

---

## 11. Non-functional requirements

### 11.1 Performance budgets

| Metric | Budget | Measurement |
| --- | --- | --- |
| Cold start to first frame | < 1.2 s (mid-tier, API 30) | Macrobenchmark |
| Cold start to usable home | < 2.0 s | Macrobenchmark + Baseline Profile |
| Search keystroke → results (local) | < 80 ms | unit benchmark on FTS query |
| Technique detail from cache | < 120 ms | Compose measurement test |
| Graph layout, 36 nodes | < 16 ms (one frame) | pure-Kotlin benchmark |
| Scroll jank | 0 frames > 32 ms | Macrobenchmark `frameTiming` |
| Download size | < 12 MB | Play Console |
| APK install size | < 30 MB | `apkanalyzer` |

Mechanisms: Baseline Profile generated in CI and shipped; R8 full mode with resource shrinking; `@Immutable` domain models; `LazyColumn` with stable keys; Coil downsampling to the target size; no reflection-based JSON.

### 11.2 Security and privacy

- HTTPS only. `network_security_config.xml` blocks cleartext in release and permits `10.0.2.2` / `localhost` in debug only.
- Certificate pinning: optional, with a backup pin and a documented rotation runbook. Pin the SPKI of the API host, not the leaf certificate.
- `android:allowBackup="false"`, or backup rules that exclude the token store and the outbox.
- No API keys, no analytics SDKs beyond crash reporting; if Crashlytics is added, disable ad-ID collection and scrub email from breadcrumbs.
- Play Data Safety: collects email (account), user-submitted contribution text; no location, no contacts, no ad ID.
- Release builds are non-debuggable, `minifyEnabled`, with `mapping.txt` uploaded per release.

### 11.3 Accessibility

- TalkBack: every icon-only control has `contentDescription`; decorative icons are `null`.
- Graph has a list equivalent (§7.3) and per-node semantics.
- 48 dp minimum touch targets, 8 dp minimum spacing between adjacent targets.
- Contrast ≥ 4.5:1 for body, ≥ 3:1 for large text — verify the indigo-on-white and amber-on-white pairs specifically.
- Font scale to 200% without clipping; no fixed-height text containers.
- Respect `Settings.Global.ANIMATOR_DURATION_SCALE = 0` (reduce motion).

---

## 12. Testing strategy

| Layer | Tool | What it proves | Status |
| --- | --- | --- | --- |
| Domain (layout, progress, search normalisation, enum parsing) | JUnit 4 | Determinism, no node overlap, unknown enum never throws, XP/level inverse holds | **41 tests green** |
| DTO mapping | JUnit + golden JSON captured from the real API | Contract drift is caught on the first run after an API change | not built |
| DAO / migrations | Room `MigrationTestHelper` (instrumented) | Schema v1→v2 preserves the cached catalogue and creates the progress tables | **2 tests green** |
| Repository / sync | MockWebServer | 304, 429, partial page, delete-on-absence guard | not built |
| ViewModel | Turbine | State sequence, not just final state | not built |
| UI | Compose `createAndroidComposeRule` | Critical paths: search → detail → explore → contribute | not built |
| Screenshots | Roborazzi | Brand tokens, dark theme, belt badges, graph layout | not built |
| End-to-end | Macrobenchmark + a nightly emulator smoke | Startup budget, jank, cold start with snapshot | not built |

**What is actually covered today** is the two pure functions and the migration — which is the right first slice, because those are the three places where a bug is silent rather than visible. A wrong ring layout looks like a crowded graph; a wrong level curve looks like a number; a broken migration looks like a crash only on upgrade. Everything else fails loudly in use.

The progress engine's 27 tests are worth listing because they are the specification in executable form: the triangular curve and its inverse agree across a range; a level is never 0 and never negative; `xpToNextLevel` is never 0; a streak survives the same day, tolerates one missed day, breaks at two, and handles a leap day; a zero denominator yields 0f rather than NaN; a mark is reversible and leaves no residue in the totals.

**Golden fixtures are the contract test.** Commit a `fixtures/` directory of real responses (`/v1/techniques?limit=100`, one detail, one graph, one search, one error envelope, one 429). A CI job diffs the live staging API against these fixtures weekly and opens an issue on drift. That is cheaper than a shared schema module and catches the thing that actually breaks clients: a renamed field.

---

## 13. Build, CI, and release

### 13.1 Gradle

- Version catalog (`gradle/libs.versions.toml`) as the only version source.
- `compileSdk 36`, `minSdk 26`, `targetSdk 36`.
- Build types: `debug` (applicationId suffix `.debug`, cleartext allowed), `staging` (same signing as release, staging base URL), `release` (minified, shrunk, signed).
- `buildConfigField("String", "API_BASE_URL", ...)` per flavour — never a hardcoded host in source.
- `vectorDrawables.useSupportLibrary = true`; no PNG densities beyond the launcher.

### 13.2 CI

```
android-ci.yml        PR + main
  ├─ ./gradlew spotlessCheck lint
  ├─ ./gradlew testDebugUnitTest
  ├─ ./gradlew verifyRoborazziDebug
  ├─ ./gradlew assembleDebug  (artifact: APK for QA)
  └─ cache: ~/.gradle, ~/.android/build-cache

android-release.yml   tag v*
  ├─ ./gradlew bundleRelease (signing from secrets)
  ├─ ./gradlew baselineProfile  → profile rules committed back
  ├─ upload mapping.txt
  └─ Play internal track, staged rollout 10 → 50 → 100
```

CI uses **JDK 17** so builds are reproducible across agents. Locally the JDK is not a constraint: this project was built and launched end to end on Android Studio's bundled JDK 25 with Gradle 9.5.1 and AGP 8.13.2. AGP 8.x requires JDK 17 as its *language level* (`compileOptions` / `jvmTarget` 17), not as the JVM that runs Gradle.

One local gotcha: if Gradle picks up a newer JDK (a JDK 27 was on `PATH` on the authoring machine), `compileDebugKotlin` still passes, but `assembleDebug` fails in `JdkImageTransform` because that JDK's `jlink` cannot build the `android-36` core-system image. `gradle.properties` therefore pins `org.gradle.java.home` to Android Studio's JBR. Keep that pointer on a JDK that can run `jlink` for the installed platform; do not "clean up" the entry because compilation alone looks fine without it.

One version constraint is hard, though: **AGP 8.x does not run on Gradle 9.6+**. Gradle 9.6 removed `org.gradle.api.problems.internal.InternalProblems`, which AGP 8.x still calls, so every task fails during configuration with:

> Plugin 'com.android.internal.application' relies on 'org.gradle.api.problems.internal.InternalProblems', a Gradle internal API that was removed in Gradle 9.6.0.

The wrapper is pinned to `9.5.1` with a comment explaining why. Android Studio's upgrade assistant will offer Gradle 9.6 — accept it only together with AGP 9.x, which is the first line that supports it. Bumping one without the other breaks the build before any source is compiled. It has silently re-applied the bump on this machine: if a build suddenly reports a duplicate `kotlin` extension, check `apps/android/gradle/libs.versions.toml` (AGP/Kotlin/KSP) and the wrapper URL before looking at application code.

### 13.3 Versioning

`versionName` from the git tag (`1.4.0`), `versionCode` = `major*10000 + minor*100 + patch` plus a CI offset. No manual bumps.

### 13.4 App Links

`https://rollsense.app/techniques/*` and `/positions/*` open the app when installed, with the site as fallback. Requires `assetlinks.json` at `/.well-known/` on the web host and `autoVerify="true"` in the manifest. This is what makes "share a technique" work across web and app without inventing a second URL scheme.

---

## 14. Risks

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| Graph unreadable at phone width | High | High | Ring layout + 36-node cap + list toggle; usability test with 5 practitioners before building filters |
| Offline snapshot drifts from server | Medium | High | Version stamp + weekly CI regeneration + FTS parity canaries |
| Auth work blocks release | Medium | High | Build against cookie jar now; schedule token endpoint in the same sprint as the contribute screen |
| Detail fetch storm on first sync (N requests) | High on cold install | Medium | Bundled snapshot makes it a no-op; `updated_since` before the catalogue grows |
| Two search rankers diverge | Medium | Medium | Local search is explicitly a fallback; never merge result sets |
| YouTube hand-off breaks (app not installed, region block) | Medium | Low | `Intent.createChooser` + https fallback |
| Enum added server-side crashes old builds | Low | High | Tolerant enum parser with `UNKNOWN`, covered by a test that feeds a fabricated new value |
| Compose recomposition on graph pan | Medium | Medium | `graphicsLayer` transform only; layout result cached in `remember(payload)` |
| Team of one, seven modules | Medium | Low | **Realised** — shipped as one `:app` module with package-level boundaries. Re-extract per module when a second developer joins. |
| Progress lost on uninstall / device change | High | Medium | Accepted and disclosed: Profile says progress is device-local. Recovery path is a future `/v1/progress` behind `ProgressRepository`, not a schema change. |
| User marks techniques dishonestly, then resents the app | Low | Low | Three honest states instead of a 1–5 rating; no streaks-for-the-sake-of-it, no daily nag. The product is a reference tool first. |

---

## 15. Delivery plan

Each phase ends with something demonstrable on a device.

| Phase | Scope | Exit criterion |
| --- | --- | --- |
| Phase | Scope | Exit criterion | State |
| --- | --- | --- | --- |
| **M0 — Skeleton** (1 wk) | Gradle, Hilt, theme, navigation, network, error envelope, CI | App launches, shows a live technique list from the local API | **done** |
| **M1 — Offline catalogue** (2 wk) | Room schema, snapshot import, sync engine, search screen + FTS | Airplane mode: search "juji gatame" and open the record with no network | **done except the bundled snapshot** — sync + FTS work; the `assets/` snapshot is still follow-up #4 |
| **M2 — Technique detail** (2 wk) | Detail screen, video hand-off, chains, aliases, stale/404 states | Full record readable offline; video opens in YouTube at the right timestamp | **done except chains** — no `/chains` call; follow-up #3 |
| **M3 — Graph** (2 wk) | Ring layout, gestures, bottom sheet, list toggle, routes tab | 36-node graph renders in one frame; TalkBack can traverse it | **done** |
| **M4 — Curriculum** (1 wk) | Belts, positions, filters | "Blue belt" list browsable offline with counts | **done** — plus the progress layer (`gamification-design.md`) |
| **M5 — Contribute** (2 wk) | Auth, form, outbox, idempotency, 409/429 states | Submit offline, kill the app, relaunch, submission still lands exactly once | **not started** — auth is a placeholder (§9.1), no outbox |
| **M6 — Polish & release** (2 wk) | Baseline Profile, screenshot tests, a11y audit, Play listing, staged rollout | Internal track live; cold start < 1.2 s on a mid-tier device | **not started** |

Roughly 12 weeks for one developer, 7–8 for two in parallel (M3 and M5 split cleanly). Four of the seven phases are built; the two that are not are the two that need a server-side change (contributions) or a store account (release).

---

## 16. Scaffold

`apps/android/` is no longer a seed. It is a working client: 55 Kotlin sources, nine screens, a real schema with a tested migration, and a gamification layer. Everything in §1–§14 that is described as *implemented* is implemented here; the sections that describe a target state (the module split in §3.2, the contribution outbox in §9.4) are marked as such at the point of description.

```
apps/android/
├── settings.gradle.kts
├── build.gradle.kts
├── gradle.properties
├── gradle/libs.versions.toml
├── gradle/wrapper/gradle-wrapper.properties
├── README.md
└── app/
    ├── build.gradle.kts
    ├── proguard-rules.pro
    ├── schemas/dev.rollsense.app.core.database.RollSenseDatabase/{1,2}.json
    └── src/
        ├── main/java/dev/rollsense/app/
        │   ├── RollSenseApplication.kt, MainActivity.kt
        │   ├── navigation/RollSenseNavHost.kt
        │   ├── di/Modules.kt
        │   ├── core/model/{Models,Progress}.kt
        │   ├── core/network/{Dto,ApiService,Mappers}.kt
        │   ├── core/database/{Entities,CatalogueDao,ProgressDao,Migrations,RollSenseDatabase}.kt
        │   ├── core/data/{CatalogueRepository,CatalogueSync,Mappers,
        │   │              ProgressRepository,AuthRepository,SessionStore,RecentStore}.kt
        │   ├── core/progress/ProgressEngine.kt
        │   ├── core/util/{DayIndex,Gravatar,SigningIdentity}.kt
        │   ├── core/designsystem/{Color,Type,Theme,BeltColors}.kt
        │   ├── core/ui/{Components,Badges,TypeVisuals,AppBar,BrandLogo}.kt
        │   └── feature/{home,techniques,technique,explore,belts,profile,
        │                position,login,search}/*{Screen,ViewModel}.kt
        ├── test/java/dev/rollsense/app/
        │   ├── core/progress/ProgressEngineTest.kt      (27 tests)
        │   ├── core/util/GravatarTest.kt                (7 tests)
        │   └── feature/explore/RingLayoutTest.kt        (7 tests)
        └── androidTest/java/dev/rollsense/app/
            └── core/database/MigrationTest.kt           (2 tests, v1→v2)
```

**Status: built and verified on this machine.** `./gradlew :app:assembleDebug :app:testDebugUnitTest` → `BUILD SUCCESSFUL`, 41 unit tests green. `./gradlew :app:connectedDebugAndroidTest` on the `Medium_Phone_API_37.0` AVD → 2/2 migration tests green. The APK installs and runs.

**Toolchain, pinned deliberately.** Gradle **9.5.1** + AGP 8.13.2 + Kotlin 2.1.0 + KSP 2.1.0-1.0.29 + Hilt 2.53.1, on the Android Studio JBR (JDK 25) selected via `org.gradle.java.home`. The Gradle version is pinned *down*: Gradle 9.6 removed `org.gradle.api.problems.internal.InternalProblems`, which AGP 8.x still calls, so every task fails at configuration. **Do not bump Gradle without bumping AGP to 9.x.** JDK 25 is not the problem — AGP wants JDK 17 as a language level, not as the Gradle JVM.

**One build caveat worth knowing.** An interrupted build can leave the KSP or dex caches inconsistent, after which `:app:dexBuilderDebug` fails on nest-mate mismatches or missing `CatalogueDao_Impl$N` classes. The fix is not to hunt the missing class: stop the daemon (`./gradlew --stop`), move `app/build` aside, and rebuild with `--no-build-cache`. Two consecutive failures on different tasks with no source change is the signal that you are looking at cache corruption rather than a code error.

---

## 17. Open questions

1. **Is the mobile app read-only for v1?** M5 is two weeks of auth and outbox work. If contribution can wait, ship M0–M4 in eight weeks and defer the entire auth problem.
2. **Bundle a snapshot, or require one online launch?** Bundling costs ~8 MB of download and a CI job; it buys the basement scenario that justifies the app. Recommendation: bundle.
3. **Who owns the Play Console account and the `rollsense.app` domain for App Links?** Both are prerequisites for M6 and neither is a code task.
4. **Does the product want a "my game" feature** (saved positions/techniques)? It is not in the API and not in the web app; it would need local-only storage or a new endpoint. Out of scope unless requested.
5. **Analytics:** is any usage telemetry acceptable? The privacy section assumes none beyond crashes. If search-with-no-results is wanted, that needs a decision and a disclosure.
