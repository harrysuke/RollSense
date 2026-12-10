# RollSense Mobile — Gamification Design

| Field | Value |
| --- | --- |
| Document version | 1.1 |
| Status | Implemented and verified — 27 unit tests + 2 migration tests green |
| Last updated | 2026-12-10 |
| Owner | Software Architect (this engagement) |
| Scope | `apps/android/` — local progress tracking for the Android client |
| Related | [Architecture review](architecture-review.md) · [Android solution](android-solution.md) · [SAD](../sad.md) · [Data model](../data-model.md) |
| Depends on | Review findings **F1**, **F4**, **F5** — all fixed as part of this work. **F8** was retracted; the FTS rowid was never broken. |

---

## 1. What problem this solves

RollSense is an encyclopedia. Its readers are grapplers who need to find a technique, understand it, and know what it leads to. The catalogue is ~234 reviewed techniques across five belts.

That product has one obvious weakness: **it is read-only in the ways that matter.** A practitioner who studies for two years has no record of it. Opening the app on day 400 shows the same screen as day 1. There is no curriculum, no sense of position, and no memory of what they have already covered.

Gamification here means closing that gap honestly:

> **"What have I actually covered, and what should I learn next?"**

This is deliberately *not* an engagement loop. There are no timers, no daily rewards, no streak-for-the-sake-of-it, no confetti. A reference tool that starts nagging you to come back is a worse reference tool.

## 2. Design principles

These are inherited from the SAD and the Android solution, extended. Each one rules out a specific, tempting design.

| # | Principle | Consequence | What it rules out |
| --- | --- | --- | --- |
| **G1** | **Progress is a local read model** | All progress state lives in Room and is derived by a pure function. The client never writes to the server for progress. | A `/v1/progress` endpoint. It would make the client a second writer to canonical state, which SAD **P1** forbids. |
| **G2** | **The denominator is the syllabus, not the cache** | Belt totals come from `/v1/belts`. Technique totals come from the server's catalogue. | "42 of 38" — a blue-belt bar computed from cached rows that has not finished syncing. |
| **G3** | **Every number is derived, never stored** | XP, level, streak, and mastery are pure functions of stored progress rows. Nothing accumulates a counter. | A `total_xp` column that drifts from the rows it summarises. |
| **G4** | **Progress survives a catalogue re-sync** | Progress rows key on technique **slug**, which is stable across syncs. | Progress keyed on row id, wiped by `deleteTechniquesNotIn`. |
| **G5** | **No wall-clock in rendered markup** | Streaks are computed from a stored date index (`LocalDate.toEpochDay()`), never from `System.currentTimeMillis()` at render time. | The dashboard's hydration bug, repeated. |
| **G6** | **Marks are explicit and reversible** | The user marks a technique learned. Unmarking reverses it, including the XP. | Inference ("you opened it, so you learned it"). Silent mastery claims. |
| **G7** | **One thumb, gloves optional** | Primary actions sit in the lower 40% of the screen, ≥ 48 dp targets. | A top-right menu of five checkboxes. |
| **G8** | **Local-first, and honest about it** | The Profile screen says progress is stored on this device. | Implying a cloud account sync that does not exist. |

### 2.1 The trade-off G1 forces, stated plainly

**Progress is per-device.** It does not follow the user between phones, and it is lost on uninstall (unless Android's backup rules preserve it — they currently exclude the app).

This is the correct call for v1 for three reasons:

1. **The API has no progress model**, and adding one means a new write path, new conflict semantics, and a sync protocol — a project larger than this feature.
2. **The app's entire value proposition is offline.** A progress system that requires the network to record a mark would fail in exactly the basement scenario the app was built for.
3. **P1 exists for a reason.** The single-writer rule is the system's most important architectural constraint, and it is not worth weakening to make a learning tracker sync.

The consequence for the user is a sentence in the Profile screen, not a silent failure. And because the schema keys on slugs and the derivation is pure, a future `/v1/progress` endpoint can be added **behind** the repository without touching a single composable — that is the point of G3.

---

## 3. Domain model

All of this is **pure Kotlin with no Android imports**, living in `core/model/` and `core/progress/`, so it is unit-testable on the JVM without Robolectric — matching the testing strategy in §12 of the Android solution.

### 3.1 The learning state of one technique

```kotlin
enum class LearningState { NEW, LEARNING, LEARNED }
```

Three states, not a 1–5 scale. A five-star rating invites the user to lie to the app; three states ask a question they can answer honestly: *have I got this yet?*

- `NEW` — not marked, or explicitly unmarked.
- `LEARNING` — on the list, working through it.
- `LEARNED` — marked as known.

The state is stored per technique as a row, not as a number, so it is directly queryable and reversible.

### 3.2 The progress row

```
technique_progress(
  slug TEXT PRIMARY KEY,       -- G4: slug is stable across catalogue syncs
  state TEXT NOT NULL,         -- LEARNING | LEARNED
  belt TEXT NOT NULL,          -- captured at mark time
  marked_at INTEGER NOT NULL,  -- epoch day index, for streaks
  updated_at INTEGER NOT NULL  -- epoch millis, for display ordering
)
```

`belt` is captured when the technique is marked, not derived on read. A technique's belt category can change server-side if a rule set is corrected; the learner's history should not silently move between belts when it does.

`marked_at` is an **epoch day index** (`LocalDate.toEpochDay()`), not a timestamp. Two reasons: streak arithmetic becomes integer comparison, and G5 is satisfied by construction — there is no clock read at render time.

### 3.3 Derived state

Everything else is computed. This is G3, and it is the decision that makes the whole feature cheap to change: **re-tuning the XP curve is a code change, not a migration.**

```
xp(technique) =
    LEARNING → 10
    LEARNED  → 25

level(n) = floor((sqrt(8n + 1) - 1) / 2) + 1     -- inverse triangular
xpToNextLevel(totalXp) = triangular(level) - totalXp
triangular(n) = n(n+1)/2
```

The triangular curve means level *n* needs *n* more XP than level *n−1*. Level 1 at 0 XP, level 2 at 1 XP, level 3 at 3 XP, level 4 at 6 XP, level 5 at 10 XP.

What that actually produces, measured rather than asserted:

| Marks (25 XP each) | XP | Level |
| --- | --- | --- |
| 1 | 25 | 7 |
| 2 | 50 | 10 |
| 5 | 125 | 16 |
| 10 | 250 | 22 |
| 50 | 1 250 | 50 |
| 100 | 2 500 | 71 |
| 234 (whole syllabus) | 5 850 | **108** |

The shape is roughly `level ≈ 7·√marks`, which is the property worth having: the first ten marks move you twenty-two levels, the last hundred move you thirty-seven. That is a deliberate choice — a beginner needs the reward density, and a brown belt does not need to be told they are levelling up for every sweep. It is also why the **level number is never the headline on a screen**; it appears as a chip beside the syllabus bar, which moves at a constant, honest rate.

The curve does front-load harder than a linear one: one mark is already level 7. That is intentional and cheap to reverse — the XP table is three constants in `ProgressEngine`, and the level formula is one line.

**XP is reversible.** Unmarking a `LEARNED` technique removes its 25 XP. Total XP is always recomputed from rows, so it can never drift from what the user actually did.

### 3.4 Streaks

A streak counts **consecutive days on which at least one technique was marked**, ending today or yesterday.

```kotlin
fun streak(markedDays: Set<Int>, today: Int): Int {
    var day = if (today in markedDays) today else today - 1
    if (day !in markedDays) return 0
    var count = 0
    while (day in markedDays) { count++; day-- }
    return count
}
```

The `today`/`yesterday` distinction is the standard "grace" rule: opening the app in the morning before you train does not break yesterday's streak. A streak of 0 means "no marks yet" and the UI says so plainly rather than showing a broken-streak message.

### 3.5 Belt progress

```
beltProgress(belt) = learned(belt) / total(belt)
```

`total(belt)` comes from the server's `/v1/belts` response and is stored in a local `belts` table. `learned(belt)` comes from the progress rows.

This is G2, and it is why F5 had to be fixed first. On a device that has synced three techniques, the blue-belt bar must still read **0 of 42**, not 0 of 0 — a zero denominator is a bug that looks like a feature.

### 3.6 Mastery summary

The Profile screen shows one number per belt and a headline:

```
headline = totalLearned techniques / totalTechniques
```

with the breakdown by belt. Nothing is shown for a belt the learner has not touched, because a row of zeros is noise.

---

## 4. Where it surfaces

| Surface | What it shows | Why there |
| --- | --- | --- |
| **Technique detail** | A single "Mark as learned" / "On my list" action. Tapping again unmarks. | This is where the decision happens. The user has the record open and is deciding whether they have it. |
| **Home** | Headline progress: *"23 of 234 techniques learned"*, plus a level chip. | One glance on open. No navigation required. |
| **Belts** | Per-belt progress bars with the server's totals. | "What should I learn next?" is already this screen's job. Progress belongs here. |
| **Profile** | Full breakdown by belt, streak, level, XP, and the device-local disclosure. | Where you audit what the app believes. |

The bottom navigation is unchanged at five destinations. Gamification did not earn a sixth tab, and adding one would have violated the information architecture in §8.1 for a feature that is, by design, secondary to the catalogue.

### 4.1 The mark action

A single 48 dp button at the bottom of the technique screen, above the existing action bar. It is a **toggle**, not a menu:

- `NEW` → "Mark as learned" → `LEARNED` (+25 XP)
- `NEW` → "Add to my list" → `LEARNING` (+10 XP)
- `LEARNED` → "Learned ✓" → tap → back to `NEW` (−25 XP)

Three states means the button needs to cycle, so the actual control is a small segmented pair — "Learning" and "Learned" — plus a clear action. This is a two-tap maximum interaction, and it is reversible, which is G6.

### 4.2 Level and XP presentation

Level appears as a chip, not a headline. XP is shown on the Profile screen only. Putting XP in the primary surface would imply that the score is the point; the point is the catalogue.

The chip reads **"Level 7"** and nothing else on Home. No progress bar to the next level, no "142 XP to level 8". The curve in §3.3 is quadratic in disguise, so near-linear spacing makes the level number meaningful — but the number itself is not the goal, and the UI does not pretend otherwise.

---

## 5. Persistence

### 5.1 New Room tables

```
belts(code TEXT PRIMARY KEY, name TEXT, order_index INTEGER, count INTEGER)
technique_progress(slug TEXT PRIMARY KEY, state TEXT, belt TEXT,
                   marked_at INTEGER, updated_at INTEGER)
progress_activity(day INTEGER PRIMARY KEY, marks INTEGER)
```

`belts` mirrors the server's `/v1/belts` payload exactly. The API's belt derivation is non-obvious — `belts.py` takes the *strictest* minimum belt across IBJJF Gi and No-Gi, falling back to the strictest other rule set — so the client stores what the server says and never recomputes it.

`technique_progress` has no foreign key to `techniques`. A foreign key would cascade-delete a learner's history when a technique is delisted, and would break under the sync boundary. Slug-keyed rows with no FK are the correct shape for G4.

**`progress_activity` is the third table, and it is not redundant.** `technique_progress.marked_at` records when a technique was *first* marked, so it cannot answer "which days did I train?" — a row unmarked and re-marked loses its original day, and a row whose state changes from `LEARNING` to `LEARNED` has two days of activity but only one column to hold them. The streak needs a monotonic ledger of *days on which something happened*, independent of which technique it happened to. One row per active day, `marks` counting the marks made that day, appended on every transition into a non-`NEW` state.

The alternative — deriving active days from `technique_progress.marked_at` — is what the v1.0 draft assumed, and it is wrong in three ways: it loses history on unmark, it collapses multiple marks on one day into one row's timestamp, and it makes the streak a function of the *current* set of marks rather than of the *history* of marking. The ledger costs one integer per training day and makes the streak honest.

`marks` is stored rather than derived for the same reason the table exists at all: it is the one number that cannot be recomputed after the fact.

### 5.2 Schema migration

The database moves from **version 1 to version 2**. The existing builder uses `fallbackToDestructiveMigration()`, which would destroy the cached catalogue — and with it the progress rows.

**A real `Migration(1, 2)` is therefore required.** This is a change from the seed-build posture the current code comments describe, and it is the right change now: once the database holds user progress, "destroying the cache is acceptable" stops being true. The migration adds the three tables and touches nothing else — no column on `techniques` changes, so the cached catalogue survives untouched.

The migration is registered explicitly and `fallbackToDestructiveMigration()` is **removed**. An unhandled version now throws rather than silently deleting a learner's history — a loud failure is correct for user data. `MigrationTest` exercises it both ways on a device: a populated v1 database upgrades to v2 with its catalogue intact and the three new tables present and empty, and a fresh install creates the same schema.

### 5.3 Sync behaviour

`CatalogueSync` gains a third step: fetch `/v1/belts` and upsert the counts. It is a single call and it is cheap.

The ordering constraint matters: belt counts are fetched **after** the technique list, and technique rows are never deleted based on the belt response. A failed belt fetch leaves the previous counts in place, which is the correct behaviour for a denominator — a stale count is better than a zeroed one.

### 5.4 What is *not* synced

Progress rows are **never** uploaded and **never** deleted by a sync. `deleteTechniquesNotIn` removes catalogue rows; it does not touch `technique_progress`. If a technique is delisted, its progress row survives, harmlessly — and if it returns, the learner's mark is still there. That is G4 working as intended.

---

## 6. Data flow

```
User taps "Learned"
      │
      ▼
TechniqueViewModel.markLearned(slug)
      │  writes technique_progress row (slug, LEARNED, belt, dayIndex)
      ▼
Room ──Flow──> ProgressRepository.observeProgress()
      │
      ▼
ProgressEngine.derive(rows, belts, catalogue)   ← pure function
      │
      ▼
ProgressSnapshot { xp, level, streak, learnedByBelt, totalsByBelt }
      │
      ▼
HomeViewModel / BeltsViewModel / ProfileViewModel
      │
      ▼
Compose screens
```

The engine is a pure function of `(progressRows, beltRows, catalogueRows, today)`. It performs no I/O, holds no state, and does not read the clock — `today` is passed in. This makes it fully testable and makes every screen derive from one source of truth.

---

## 7. Testing

| Layer | Tool | What it proves |
| --- | --- | --- |
| XP / level curve | JUnit | Triangular inverse is correct; level boundaries are exact |
| Streak arithmetic | JUnit | Same-day, yesterday-grace, broken streak, single day, leap-year boundary |
| Derivation | JUnit | Totals sum correctly; a zero-denominator belt yields 0, not NaN |
| Reversibility | JUnit | Unmarking returns exactly the XP that marking awarded |
| Migration | `MigrationTestHelper` | v1 → v2 preserves the cached catalogue and adds both tables |

The streak test is the one that matters most: date arithmetic is where this class of feature usually goes wrong.

---

## 8. Risks

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| Belt counts stale if `/v1/belts` fails | Medium | Low | Keep the previous counts; a stale denominator is better than a zeroed one. The API call is one request. |
| Users expect cross-device sync | **High** | Medium | The Profile screen states progress is on this device. G8 makes the limitation visible rather than surprising. |
| Marking becomes a checkbox-farming activity | Medium | Low | No XP is awarded for unmarking-and-remarking beyond the reversal. There is no leaderboard and no comparison, so there is nothing to farm *against*. |
| A catalogue re-sync changes belt totals and a bar moves | Low | Low | Expected and correct — the syllabus changed. Captured belt on the progress row keeps *history* stable while the *denominator* updates. |
| The progress table grows unbounded | Low | Low | One row per marked technique, capped at the catalogue size (~234). Negligible. |

---

## 9. Explicitly out of scope

- **Server-side progress sync.** A `/v1/progress` endpoint and its conflict semantics. G1 explains why; the repository boundary is where it would attach.
- **Spaced repetition / review scheduling.** A real learning system needs a server-side scheduler to be honest about what to review today. On-device, it would guess.
- **Leaderboards, social comparison, sharing.** RollSense has no social layer and adding one would be a different product.
- **Streak repair, streak freezes, paid streak protection.** Engagement mechanics, not learning mechanics.
- **Achievements/badges as a separate reward tier.** The level already encodes progress; a second currency would compete with it.

---

## 10. Change log

| Version | Date | Change |
| --- | --- | --- |
| 1.0 | 2026-12-09 | Initial design and implementation. |
| 1.1 | 2026-12-10 | Corrected the level-68 claim to the measured level 108 and replaced the prose with a measured marks→level table (§3.3). Marked as implemented after 27 unit tests and 2 migration tests passed. Removed F8 from the dependency list — that finding was retracted. |
