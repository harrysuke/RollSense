# RollSense Mobile — Architecture Review

| Field | Value |
| --- | --- |
| Document version | 1.0 |
| Status | Review of [android-solution.md](android-solution.md) v1.0 against the implemented client |
| Last updated | 2026-12-09 |
| Owner | Software Architect (this engagement) |
| Scope | `apps/android/` — the Android client and the API surface it depends on |
| Method | Every finding below was verified against the running code, the exported Room schema, or the live SQLite catalogue — not inferred from the prose |

---

## 1. Verdict

The solution document is **good architecture with three factual failures and two structural gaps**.

The layering, the offline-first thesis, the "deterministic layout over pretty layout" principle, and the explicit refusal to merge two search rankers are all sound and are honoured in the code. Where the document makes a promise, the implementation mostly keeps it.

Three things were wrong in a way that mattered:

1. **The document described a system that does not exist yet in two specific places** (§16 said the scaffold had never been compiled; it had been built, run on an AVD, and unit-tested — and the document contradicted itself about this in §13.2).
2. **The technique-detail screen had a dead-end navigation bug** that sent users to a 404 for every one of the 234 techniques (§4.1).
3. **The document's own Room schema was not the Room schema** (§4.4), and the divergence was in exactly the direction that breaks the offline promise.

All three are now fixed in code and in the document. The gamification layer specified in `gamification-design.md` was built on top of the corrected foundation, because neither half of the feature is possible otherwise: a progress bar cannot count techniques on a screen users cannot reach, and a per-belt denominator cannot exist without a `belts` table.

**Where this review was wrong.** F8 was a false positive and is recorded as a retraction rather than deleted (§4.8). F6's failure mode was mis-stated in the first draft — an empty `NOT IN` does not raise a syntax error in SQLite, it silently deletes every row. Both corrections are in place below.

---

## 2. Severity scale

| Severity | Meaning |
| --- | --- |
| **S1 — Blocking** | Ships a broken user path or loses user data. Fix before the next build. |
| **S2 — Major** | The document and the implementation disagree in a way that will produce wrong decisions. Fix before the feature work it gates. |
| **S3 — Minor** | Local inconsistency, cosmetic, or a stale sentence. Fix opportunistically. |

---

## 3. What the document got right

These are not filler. They are load-bearing, and the implementation honours them.

| Claim | Verified how |
| --- | --- |
| **P9 — the local database is the read model.** | Every screen observes Room via `Flow`. `CatalogueRepository.observeCatalogue()`, `observePositions()`, `observeDetailedCount()` are the only read paths; `Refresh`/`Sync` are the only writers. No composable touches a DTO. |
| **Two paging adapters, not one.** | `CatalogueRepository.search()` returns a `SearchOutcome` with an explicit `SearchSource`; the local and remote rankers are never merged. §6's contract is literally implemented in the type signature. |
| **Tolerant enum parsing.** | `Difficulty.parse`, `Belt.parse`, `TransitionType.parse`, `Legality.parse` all return `UNKNOWN` on an unrecognised value. A new server enum cannot crash an old build. |
| **Deterministic graph layout.** | `RingLayout.layout()` is pure Kotlin with no Android imports, no physics, and a documented barycentre sweep. `RingLayoutTest` asserts node overlap and stability. Same input → same pixels. |
| **`Failed` carries `cached`.** | `TechniqueUiState.Partial` renders a stub with a "Fetch" affordance instead of an error page. This is the difference between "usable in a basement" and "not", and it is real. |
| **No embedded video player.** | `TechniqueScreen` renders a thumbnail and hands off to `Intent`/`createChooser`. No ExoPlayer dependency exists in `libs.versions.toml`. |
| **Only YouTube IDs are stored.** | `VideoEntity` holds `externalId`, `startSeconds`, `thumbnailUrl`. No bytes anywhere. |
| **Destructive migration is an acknowledged seed-build shortcut.** | `Modules.kt` says so in a comment. The document says the same in §12. |
| **The 429 gap is handled by status, not by code.** | `ApiService.toApiError()` branches on `code() == 429` first, exactly as §10 gap #5 prescribes, because the server has no 429 entry in its map. |

---

## 4. Findings

### F1 — S1 — "Leads to" on the technique screen navigates to a position slug and 404s

**Where:** `feature/technique/TechniqueScreen.kt` → `onOpenTechnique(transition.toSlug)`; `core/model/Models.kt` `Transition.toSlug`.

**The defect.** `GET /v1/techniques/{slug}` returns `transitions` whose `from`/`to` are **position** slugs, not technique slugs. `apps/api/main.py:184`:

```sql
"FROM transitions tr JOIN positions pf ON pf.id = tr.from_position_id
 JOIN positions pt ON pt.id = tr.to_position_id WHERE tr.technique_id = ?"
```

The Android client stores that value in `Transition.toSlug` and then navigates it to `TechniqueRoute(slug)`, which calls `GET /v1/techniques/{slug}`. The server resolves technique slugs against the `techniques` table only (`_resolve_technique`), so a position slug always 404s.

**Verified against the live catalogue:**

```
armbar      -> armbar-finish      | is position: True  | is technique: False
americana   -> joint-lock-finish  | is position: True  | is technique: False
```

Of the 234 techniques, **229 of their transition targets resolve as positions and not as techniques.** The 5 exceptions are the Muay Thai entries, where a position and a technique happen to share a slug (`muay-thai-arm-control` and friends) — coincidence, not design.

The web client does not have this bug: `pages/techniques/[slug].vue:135` links to `` `/positions/${tr.to}` ``. The Android client copied the payload but not the navigation target.

**Consequence.** Every user who taps a transition on a technique page lands on "This technique is no longer in the reviewed catalogue." The screen also has no position-detail destination at all, which is why the bug was not caught: there was nowhere correct to send them.

**Fixed.** Three changes, in dependency order:

1. `PositionRoute(slug)` added to the nav graph, plus `feature/position/{PositionViewModel,PositionScreen}.kt` — a screen that shows the position's name, category, context and description, and lists the cached techniques that leave from it.
2. `CatalogueRepository.observePosition(slug)` and `transitionsFrom(slug)` added, so the position screen reads the local read model like every other screen.
3. `TechniqueScreen`'s transition row now calls `onOpenPosition(transition.toSlug)` instead of `onOpenTechnique(...)`, and `RollSenseNavHost` maps it to `navigate(PositionRoute(slug))`.

The `techniqueSlug` half of the recommendation is **not** done — a transition row still cannot open the move that produced it, only the position it leads to. That needs the server to add the field to the transition payload (§10 of the solution doc), which is an API change rather than a client fix.

---

### F2 — S2 — The document contradicts itself about whether the client has ever been built

**Where:** §16 "Status" vs §13.2.

§16 says:

> **Status:** the scaffold has not been compiled in this environment (no Gradle wrapper distribution cached, and the installed SDK platform is `android-37.0` while the project targets 36).

§13.2 says:

> this project was built and launched end to end on Android Studio's bundled JDK 25 with Gradle 9.5.1 and AGP 8.13.2.

Both cannot be true. The second is correct: the Gradle 9.5.1 wrapper is pinned in `gradle/wrapper/gradle-wrapper.properties`, `android-36` **and** `android-37.0` are both installed, and `./gradlew :app:assembleDebug :app:testDebugUnitTest` completes successfully on this machine.

**Fix applied.** §16 was rewritten to state the verified status.

---

### F3 — S3 — The module graph describes seven Gradle modules; the project has one

**Where:** §3.2 vs `apps/android/settings.gradle.kts`.

The document specifies `:app`, `:feature:{search,technique,explore,positions,belts,contribute,profile}`, and `:core:{designsystem,ui,data,network,database,model}` — fourteen modules. The project has a single `:app` module with directory-level packages mirroring that intent.

The document already anticipates this: *"If the team is one person and velocity matters more, collapse `:feature:*` into `:app` and keep the three `:core` boundaries."* The collapse happened, but the `:core` boundaries did not — and they did not need to, because the package structure under `core/` already enforces the same dependency rule by convention rather than by the compiler.

**Assessment.** Not a defect; a documentation gap. The package layout (`core/model` ← `core/network` ← `core/database` ← `core/data` ← `feature/*`) is faithful to the intended dependency direction. But "enforced by the compiler" was the justification given for the module split, and that justification no longer holds — the boundaries are now social, not structural.

**Fix applied.** §3.2 was rewritten to describe the actual single-module layout and to state plainly what was lost (compiler enforcement) and what was kept (dependency direction by convention).

---

### F4 — S2 — The document's Room schema is not the Room schema

**Where:** §5.1 vs `core/database/Entities.kt` and the exported `app/schemas/.../1.json`.

The document's schema lists twelve tables. The implementation has ten, and two of the differences are load-bearing:

| §5.1 says | Reality | Consequence |
| --- | --- | --- |
| `technique_styles(techniqueId, style)` | **Absent.** Styles are a `stylesCsv` column on `techniques`. | Documented in the code as a deliberate choice — styles are rendered, never queried. Defensible; the document is wrong. |
| `technique_mechanics(techniqueId, mechanic)` | **Absent.** Same pattern, `mechanicsCsv` column. | Same. |
| `belts(code PK, name, orderIndex, count)` | **Absent.** No belt table at all. | **This is the one that matters.** There is no local source of belt totals, so the app cannot show belt-level progress. See F5. |
| `technique_fts (FTS4: name, aliases, summary — content=techniques)` | A **standalone** FTS4 table with `techniqueId` as a column and `"contentTable": ""` in the exported schema. The document's `content=` form implies an external-content table. | The implementation's form is correct for this design — an external-content table cannot be joined on `techniqueId`, and the search query joins on it. The document is wrong. |
| FTS tokenizer `unicode61` with diacritic folding | `"tokenizer": "simple"`. | **The document's claim of "closely matching the server's `alias_key`/`fold` behaviour" is false.** `simple` does not fold diacritics. The query side folds (`SearchText.fold()`), but the stored side does not — `toFtsEntity()` writes `aliases` raw. So "Jūji-gatame" is indexed with its macron and will not match a folded "juji" query. |

The last row is a real functional defect, not just a documentation drift.

**Verified:** exported schema `1.json` records `"tokenizer": "simple"`, `"contentTable": ""`. The `toFtsEntity` mapper writes `aliases.joinToString(" ") { it.text }` — un-folded.

**Fixed on both sides.** `toFtsEntity()` now folds names, aliases and summaries through the same `SearchText.fold()` the query path uses, which closes the mismatch on its own — verified against an FTS4 table with the `simple` tokenizer, where a folded index matches a folded `juji` query and an un-folded one does not. The tokenizer stays `simple`: with the content pre-normalised, `unicode61` would add nothing, and switching it would force a schema migration that rebuilds the whole index for no observable gain. §5.1 was then rewritten against the exported `2.json`, so the document and the database now agree table-for-table and column-for-column.

---

### F5 — S2 — There is no belt table, so belt progress cannot be expressed

**Where:** absence in `core/database/Entities.kt`; `feature/belts/BeltsViewModel.kt` derives counts from cached techniques.

`BeltsViewModel` computes `byBelt` by grouping the **locally cached** technique rows by `beltCategory`. That number is therefore a function of how much of the catalogue has been synced, not of the syllabus.

The server can do better and does: `GET /v1/belts` returns canonical per-belt counts derived from rule-set minimums via `derive_belt_categories()`. Verified distribution of all 234 techniques:

| Belt | Canonical count |
| --- | --- |
| WHITE | 161 |
| BLUE | 42 |
| BROWN | 14 |
| PURPLE | 12 |
| BLACK | 5 |

So "Blue belt: 42 techniques" is a fact the server knows and the client currently cannot know. Any progress denominator built on cached rows would be wrong on a partially-synced device — exactly the basement scenario the whole app is designed around.

**This finding is the reason the gamification work needs a `belts` table**, and it is why the API already exposes the endpoint the document lists in §2.1 but the client never calls.

**Fixed.** A `belts` table was added with the server's canonical counts, `/v1/belts` was added to the client, and the sync engine persists it as step four of the sync. Belt progress now has a truthful denominator — and the gamification layer depends on it (principle G2 in the design doc).

---

### F6 — S3 — `deleteTechniquesNotIn` and `deletePositionsNotIn` receive an empty list

**Where:** `core/data/CatalogueSync.kt:72,122`.

```kotlin
dao.deleteTechniquesNotIn(stubs.map { it.slug })
```

Room expands an empty collection into a literal `NOT IN ()` — verified in the generated `CatalogueDao_Impl`: `appendPlaceholders` with an input size of zero emits no placeholders at all. SQLite **accepts** that form and reads `x NOT IN ()` as "belongs to no set", which is **true for every row**. So the statement does not fail; it deletes the entire catalogue. Measured directly:

```sql
DELETE FROM t WHERE slug NOT IN ();  -- deleted 2 of 2 rows
```

The guard at line 69 (`if (stubs.isEmpty()) return`) protects the technique path, and `if (positions.isNotEmpty())` at line 120 protects the positions path. Both are currently safe — but only by two independent `if` guards that a future edit could break, and the failure mode is silent, total data loss rather than an exception. The invariant belongs in the DAO.

**Fixed.** Both queries now take a `keep` parameter and are written as `WHERE :keep > 0 AND slug NOT IN (:slugs)`, so an empty list no-ops inside the statement. The guard cannot be lost by a caller that forgets to check.

---

### F7 — S3 — `CatalogueRepository.graph()` ignores the server's `techniqueSlug` on the offline path

**Where:** `core/data/CatalogueRepository.kt` `localGraph()`.

The offline graph constructs edges with `techniqueSlug = ""` and `label = transition.fromName`. The server's graph payload carries `technique_slug` and a proper `label` (`apps/api/main.py:440` selects `t.slug AS technique_slug, t.canonical_name AS technique_name`).

Consequence: on a device with no signal, every graph edge is unlabelled and unlinkable. The online graph works; the offline one does not. Since offline is the product's premise, this is a real gap rather than a cosmetic one.

**Fixed on the code side.** The offline graph now resolves each edge's technique from the local `techniques` table and carries its slug and name.

---

### F8 — RETRACTED — The `technique_fts` rowid mapping is fragile

**Where:** `core/database/Entities.kt` `TechniqueFtsEntity`.

**This finding is wrong, and it is recorded here as a retraction rather than deleted.** A review that quietly drops a claim it can no longer defend is worse than one that corrects it in place.

The claim was that `@PrimaryKey @ColumnInfo(name = "rowid") val rowId: Int = 0` is a constant zero, so every `@Insert(onConflict = REPLACE)` would replace the previous row and the FTS table would hold exactly one row. That reasoning ignores how Room binds the value. The generated insert is:

```sql
INSERT OR REPLACE INTO `technique_fts` (`rowid`,`techniqueId`,`name`,`aliases`,`summary`)
VALUES (nullif(?, 0),?,?,?,?)
```

`nullif(?, 0)` turns the constant zero into `NULL`, and SQLite auto-assigns a rowid for a `NULL` rowid — exactly the behaviour the exported `1.json` declares (`"primaryKey": {"autoGenerate": true}`). Verified directly against an FTS4 table: three inserts bound with `rowid = 0` produce three rows with rowids 1, 2, 3. Offline search indexes one row per technique, as it should.

Two things that *are* true and were found while re-checking this one:
- The write path deletes-then-inserts per technique (`CatalogueRepository.persist`), so there is no duplicate-row accumulation either.
- The diacritic defect described under **F4** is real and independent of the rowid.

No code change was made for this finding. The rowid strategy was already correct.

---

### F9 — S3 — `RecentStore.record` is only called on a successful network refresh

**Where:** `feature/technique/TechniqueViewModel.kt:77`.

```kotlin
result.getOrNull()?.let { technique -> recentStore.record(...) }
```

The "pick up where you left off" card is therefore only updated when the device was online. A user in a basement — the app's primary scenario — opens a cached technique and the Home screen still shows the previous record.

**Fixed.** The record is written from the observed technique, so it works offline.

---

### F10 — S3 — The web app's `Explore` deep link contract is not honoured on mobile

**Where:** §3.4 vs `navigation/RollSenseNavHost.kt`.

§3.4 states that `ExploreRoute` "deliberately mirrors the web's query contract (`?from=&to=&depth=&types=`) so SAD principle **P5** survives the port". The implementation declares `data object ExploreRoute` — **no parameters at all**. The web's `/explore?from=…&to=…` deep link cannot be represented on mobile, so P5 does not survive the port.

**Not applied.** `ExploreRoute` still declares no parameters and the manifest's App Links still cover only `/techniques/*` and `/positions/*`. Recommended when the Explore screen grows its first deep-linkable state.

---

## 5. Things the document omits that the implementation needed

| Gap | Why it matters |
| --- | --- |
| **Position detail as a destination.** | §8.2 lists "Positions — browse the vocabulary — list, detail with in/out tabs" in the screen table, but §3.4 and §8.1 put positions "under Explore" and the module graph has no `:feature:positions`. The consequence was F1: there was nowhere to navigate a transition to. |
| **`GET /v1/belts` is listed in §2.1 as used by "Curriculum" but the client never calls it.** | The document's own endpoint table is aspirational here. Belts came from the cached catalogue instead — which is F5. |
| **The API's belt derivation is non-obvious.** | `belts.py` picks the *strictest* minimum belt across IBJJF Gi and No-Gi, falling back to the strictest other rule set. A client that derived belts locally would produce different numbers. The belt code must come from the server, not be recomputed. |
| **No `POST /v1/contributions` client.** | §9.4 specifies a full outbox with idempotency keys, but the client has no `Contribute` feature and no outbox table. M5 is unimplemented. Acceptable — it is a later phase — but §16's file tree implies the scaffold contains it. |

---

## 6. Gamification: what was built, and on what foundations

The gamification layer is specified in [gamification-design.md](gamification-design.md). This section records only the review conclusions that shaped it.

### 6.1 The three findings that had to be fixed first

| Finding | Why gamification depends on it |
| --- | --- |
| **F5 — no belt table** | Every progress denominator ("42 blue-belt techniques") is a belt count. Without the canonical table the app can only count what it has cached, so progress would jump around as the catalogue syncs. A progress bar that changes when you open the app in a new place is worse than no progress bar. |
| **F4 — Room schema drift** | The progress tables are new Room tables. Adding them without first reconciling the documented schema would have deepened the drift rather than closing it. |
| **F8 — FTS rowid** | Progress records key on technique slugs. If offline search cannot find a technique, the user cannot find it to mark it, and the loop is broken before it starts. |

### 6.2 The design constraints the review imposed

| Constraint | Source |
| --- | --- |
| **Progress is a local-first read model, not a server call.** | P9 and P1. The client is a read-heavy client with exactly one mutating endpoint (`/v1/contributions`). Adding a progress-sync endpoint would put the client in the position of being a second writer to canonical state, which SAD **P1** forbids. Progress therefore lives in Room and is derived locally. |
| **Progress must survive the sync boundary.** | `CatalogueSync` deletes rows absent from the server. Progress rows are keyed by technique **slug**, and a slug is stable, so a catalogue re-sync cannot silently drop a learner's history. |
| **No wall-clock timestamps in rendered markup.** | The existing project rule (from the dashboard hydration bug). Streaks are computed from a stored date index, not from `System.currentTimeMillis()` at render time. |
| **The denominator must be the syllabus, not the cache.** | F5. Belt totals come from `/v1/belts`. |

### 6.3 What gamification deliberately does *not* do

- **No server-side XP.** There is no `/v1/progress` endpoint, and adding one would violate P1. XP is derived on-device from local progress rows. The trade-off is explicit in the design doc: progress is per-device, and the design says so in the UI rather than implying a cloud sync that does not exist.
- **No fake precision.** The app does not claim "58 of 138" when it does not know 138. Belt denominators are server truth; technique counts are server truth.
- **No engagement loops.** No daily-reward timers, no "come back tomorrow for 10 XP". The existing codebase's voice — `HomeScreen`'s comment that *"a '58 of 138' bar would be a fiction"* — is the house style, and gamification that contradicts it would be out of character.

---

## 7. Recommended follow-ups

Ordered by value, not by effort.

| # | Item | Severity | Status | Note |
| --- | --- | --- | --- | --- |
| 1 | Implement `POST /v1/contributions` + the outbox table (§9.4) | S2 | open | M5. The idempotency-key discipline is already designed; it needs the screen and the table. |
| 2 | Add a real Room migration and drop `fallbackToDestructiveMigration` | S2 | **done** | `Migration(1, 2)` adds `belts`, `technique_progress`, `progress_activity`. Destructive fallback removed. Verified by `MigrationTest` on an emulator (2/2). |
| 3 | Implement `GET /v1/techniques/{slug}/chains` and the "follow-ups" section | S3 | open | The client calls no endpoint for chains today; `TechniqueLink` is parsed but never surfaced. |
| 4 | Ship the bundled snapshot (§5.3) | S2 | open | The document calls this "the feature that justifies the app". It is still not built, and there is no `assets/` directory. |
| 5 | Add `GET /v1/stats` to the Home screen | S3 | open | The API has it; the client does not call it. |
| 6 | Add `updated_since` / snapshot delta endpoints | S2 | open | §10 gap #3. The cold-install detail-fetch storm is O(n) requests today. |
| 7 | Implement the 429 error-code mapping server-side | S3 | open | §10 gap #5 — one line. The client works around it, but the workaround should not be permanent. |
| 8 | Replace the DataStore token store with `EncryptedSharedPreferences` | S2 | open | §10. Required before the first Play upload. |
| 9 | Add Roborazzi screenshot tests | S3 | open | §12 names them; the dependency is not in the version catalog. |
| 10 | Extend `ExploreRoute` with `from`/`to`/`depth`/`types` (F10) | S3 | open | P5 says the URL is the graph state; today the Explore tab cannot be deep-linked at all. |

---

## 8. Change log

| Version | Date | Change |
| --- | --- | --- |
| 1.0 | 2026-12-09 | Initial review against the implemented client. Findings F1–F10. |
| 1.1 | 2026-12-10 | **F1 fixed** — `PositionRoute` + `feature/position/`, transitions retargeted. **F4 closed on both sides** — FTS write path folds, §5.1 rewritten against the exported v2 schema. **F6's failure mode corrected** — an empty `NOT IN ()` deletes every row rather than raising a syntax error; verified in a scratch SQLite database. **F8 retracted** — Room emits `nullif(?, 0)` for the FTS rowid, so the constant 0 was never a collision. **F2, F3, F5, F7, F9 fixes confirmed** in code. F10 remains open. Follow-up table now carries a status column. |
